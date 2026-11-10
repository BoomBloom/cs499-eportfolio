package com.grandstrand.contact.exception;

/**
 * Exception thrown when attempting to add a contact with an ID that already exists.
 */
public class DuplicateContactException extends ContactException {
    public DuplicateContactException(String contactId) {
        super("Contact with ID '" + contactId + "' already exists.");
    }
}
