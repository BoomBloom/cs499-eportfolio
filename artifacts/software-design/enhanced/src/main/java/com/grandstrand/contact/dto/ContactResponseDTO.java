package com.grandstrand.contact.dto;

import com.grandstrand.contact.model.Contact;

import java.time.Instant;

/**
 * Data Transfer Object (DTO) representing an outgoing contact payload.
 * <p>
 * Ensures internal domain structures are never leaked directly to external callers.
 * </p>
 */
public class ContactResponseDTO {

    private final String contactId;
    private final String firstName;
    private final String lastName;
    private final String phone;
    private final String address;
    private final String status;
    private final String timestamp;

    public ContactResponseDTO(String contactId, String firstName, String lastName, String phone, String address, String status) {
        this.contactId = contactId;
        this.firstName = firstName;
        this.lastName = lastName;
        this.phone = phone;
        this.address = address;
        this.status = status;
        this.timestamp = Instant.now().toString();
    }

    /**
     * Factory method creating a response DTO from a domain Contact entity.
     *
     * @param contact the domain entity
     * @param status  operation status descriptor (e.g. "SUCCESS", "CREATED", "UPDATED")
     * @return the constructed response DTO
     */
    public static ContactResponseDTO fromDomain(Contact contact, String status) {
        if (contact == null) {
            return null;
        }
        return new ContactResponseDTO(
                contact.getContactId(),
                contact.getFirstName(),
                contact.getLastName(),
                contact.getPhone(),
                contact.getAddress(),
                status
        );
    }

    public String getContactId() {
        return contactId;
    }

    public String getFirstName() {
        return firstName;
    }

    public String getLastName() {
        return lastName;
    }

    public String getPhone() {
        return phone;
    }

    public String getAddress() {
        return address;
    }

    public String getStatus() {
        return status;
    }

    public String getTimestamp() {
        return timestamp;
    }
}
