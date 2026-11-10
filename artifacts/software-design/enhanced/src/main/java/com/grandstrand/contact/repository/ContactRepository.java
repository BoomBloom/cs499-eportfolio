package com.grandstrand.contact.repository;

import com.grandstrand.contact.model.Contact;

import java.util.List;
import java.util.Optional;

/**
 * Repository interface defining persistence abstraction for {@link Contact} entities.
 * <p>
 * Decouples business logic from storage mechanisms, adhering to the Dependency
 * Inversion Principle and the Repository Pattern.
 * </p>
 */
public interface ContactRepository {

    /**
     * Persists or updates the given Contact in the repository.
     *
     * @param contact the non-null contact to save
     * @return the persisted contact
     */
    Contact save(Contact contact);

    /**
     * Retrieves a Contact by its unique identifier.
     *
     * @param contactId the unique contact ID
     * @return an {@link Optional} containing the contact if found, or empty otherwise
     */
    Optional<Contact> findById(String contactId);

    /**
     * Retrieves all contacts currently maintained in the repository.
     *
     * @return an unmodifiable list of all contacts
     */
    List<Contact> findAll();

    /**
     * Deletes the contact with the given unique identifier.
     *
     * @param contactId the unique contact ID
     * @return true if the contact was removed, false if not present
     */
    boolean deleteById(String contactId);

    /**
     * Determines whether a contact exists with the specified ID.
     *
     * @param contactId the unique contact ID to query
     * @return true if a contact exists, false otherwise
     */
    boolean existsById(String contactId);

    /**
     * Returns the total count of contacts currently stored.
     *
     * @return contact count
     */
    long count();

    /**
     * Purges all contacts from the repository (used primarily in test suites).
     */
    void clear();
}
