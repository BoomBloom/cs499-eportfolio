package com.grandstrand.contact.service;

import com.grandstrand.contact.dto.ContactRequestDTO;
import com.grandstrand.contact.dto.ContactResponseDTO;
import com.grandstrand.contact.exception.ContactNotFoundException;
import com.grandstrand.contact.exception.DuplicateContactException;
import com.grandstrand.contact.exception.ValidationException;
import com.grandstrand.contact.model.Contact;
import com.grandstrand.contact.repository.ContactRepository;

import java.util.List;
import java.util.Objects;

/**
 * Service layer coordinating Contact domain business logic, validation,
 * and persistence operations.
 * <p>
 * Follows the Dependency Inversion Principle by accepting a {@link ContactRepository}
 * via constructor injection. Immutability is preserved across all update operations
 * by leveraging the {@link Contact#toBuilder()} copy-builder mutation workflow.
 * </p>
 */
public class ContactService {

    private final ContactRepository repository;

    /**
     * Constructs a new ContactService backed by the specified repository.
     *
     * @param repository the persistence repository (cannot be null)
     */
    public ContactService(ContactRepository repository) {
        this.repository = Objects.requireNonNull(repository, "Repository cannot be null.");
    }

    /**
     * Adds a new validated Contact to the system.
     *
     * @param contact the Contact entity to persist
     * @throws ValidationException       if the contact is null
     * @throws DuplicateContactException if a contact with the same ID already exists
     */
    public void addContact(Contact contact) {
        if (contact == null) {
            throw new ValidationException("contact", "Contact cannot be null.");
        }
        if (repository.existsById(contact.getContactId())) {
            throw new DuplicateContactException(contact.getContactId());
        }
        repository.save(contact);
    }

    /**
     * High-level DTO creation endpoint that builds and persists a new Contact.
     *
     * @param request the incoming contact DTO
     * @return the persisted contact response DTO
     */
    public ContactResponseDTO createContact(ContactRequestDTO request) {
        if (request == null) {
            throw new ValidationException("request", "Request body cannot be null.");
        }
        if (repository.existsById(request.getContactId())) {
            throw new DuplicateContactException(request.getContactId());
        }

        Contact contact = Contact.builder()
                .contactId(request.getContactId())
                .firstName(request.getFirstName())
                .lastName(request.getLastName())
                .phone(request.getPhone())
                .address(request.getAddress())
                .build();

        Contact saved = repository.save(contact);
        return ContactResponseDTO.fromDomain(saved, "CREATED");
    }

    /**
     * Retrieves a Contact by its unique ID.
     *
     * @param contactId the contact ID to query
     * @return the matching Contact
     * @throws ContactNotFoundException if no contact exists with the specified ID
     */
    public Contact getContact(String contactId) {
        validateContactId(contactId);
        return repository.findById(contactId)
                .orElseThrow(() -> new ContactNotFoundException(contactId));
    }

    /**
     * Retrieves all contacts currently managed by the service.
     *
     * @return list of all contacts
     */
    public List<Contact> getAllContacts() {
        return repository.findAll();
    }

    /**
     * Deletes a contact from the repository by its ID.
     *
     * @param contactId the ID of the contact to delete
     * @throws ContactNotFoundException if no contact exists with the given ID
     */
    public void deleteContact(String contactId) {
        validateContactId(contactId);
        if (!repository.existsById(contactId)) {
            throw new ContactNotFoundException(contactId);
        }
        repository.deleteById(contactId);
    }

    /**
     * Updates the first name of an existing contact.
     * <p>
     * Immutability Guarantee: Rather than mutating fields via setters, this method
     * clones the existing Contact into a builder via {@link Contact#toBuilder()},
     * applies the new validated value, and replaces the repository reference.
     * </p>
     *
     * @param contactId the ID of the contact to update
     * @param firstName the new first name (max 10 characters)
     * @return the updated immutable Contact
     */
    public Contact updateFirstName(String contactId, String firstName) {
        Contact existing = getContact(contactId);
        Contact updated = existing.toBuilder()
                .firstName(firstName)
                .build();
        return repository.save(updated);
    }

    /**
     * Updates the last name of an existing contact using copy-builder mutation.
     *
     * @param contactId the ID of the contact to update
     * @param lastName  the new last name (max 10 characters)
     * @return the updated immutable Contact
     */
    public Contact updateLastName(String contactId, String lastName) {
        Contact existing = getContact(contactId);
        Contact updated = existing.toBuilder()
                .lastName(lastName)
                .build();
        return repository.save(updated);
    }

    /**
     * Updates the phone number of an existing contact using copy-builder mutation.
     *
     * @param contactId the ID of the contact to update
     * @param phone     the new 10-digit numeric phone number
     * @return the updated immutable Contact
     */
    public Contact updatePhone(String contactId, String phone) {
        Contact existing = getContact(contactId);
        Contact updated = existing.toBuilder()
                .phone(phone)
                .build();
        return repository.save(updated);
    }

    /**
     * Updates the physical address of an existing contact using copy-builder mutation.
     *
     * @param contactId the ID of the contact to update
     * @param address   the new address (max 30 characters)
     * @return the updated immutable Contact
     */
    public Contact updateAddress(String contactId, String address) {
        Contact existing = getContact(contactId);
        Contact updated = existing.toBuilder()
                .address(address)
                .build();
        return repository.save(updated);
    }

    /**
     * Updates multiple attributes of an existing contact from a request DTO.
     *
     * @param contactId the ID of the contact to update
     * @param request   the DTO containing updated field values
     * @return the updated response DTO
     */
    public ContactResponseDTO updateContact(String contactId, ContactRequestDTO request) {
        validateContactId(contactId);
        if (request == null) {
            throw new ValidationException("request", "Update request body cannot be null.");
        }

        Contact existing = getContact(contactId);
        Contact.Builder builder = existing.toBuilder();

        if (request.getFirstName() != null) {
            builder.firstName(request.getFirstName());
        }
        if (request.getLastName() != null) {
            builder.lastName(request.getLastName());
        }
        if (request.getPhone() != null) {
            builder.phone(request.getPhone());
        }
        if (request.getAddress() != null) {
            builder.address(request.getAddress());
        }

        Contact updated = builder.build();
        repository.save(updated);
        return ContactResponseDTO.fromDomain(updated, "UPDATED");
    }

    private static void validateContactId(String contactId) {
        if (contactId == null || contactId.trim().isEmpty()) {
            throw new ValidationException("contactId", "Contact ID cannot be null or empty.");
        }
    }
}
