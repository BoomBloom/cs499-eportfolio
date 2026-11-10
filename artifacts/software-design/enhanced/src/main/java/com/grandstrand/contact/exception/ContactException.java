package com.grandstrand.contact.exception;

/**
 * Base runtime exception for all Contact domain operations.
 */
public class ContactException extends RuntimeException {
    public ContactException(String message) {
        super(message);
    }

    public ContactException(String message, Throwable cause) {
        super(message, cause);
    }
}
