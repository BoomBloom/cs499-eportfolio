package com.grandstrand.contact.exception;

/**
 * Exception thrown when a contact record is not found in the repository.
 */
public class ContactNotFoundException extends ContactException {
    public ContactNotFoundException(String contactId) {
        super("Contact with ID '" + contactId + "' was not found.");
    }
}
