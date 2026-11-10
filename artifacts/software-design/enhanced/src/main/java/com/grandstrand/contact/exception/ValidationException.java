package com.grandstrand.contact.exception;

/**
 * Exception thrown when domain entity or input validation fails.
 */
public class ValidationException extends ContactException {
    private final String fieldName;

    public ValidationException(String fieldName, String message) {
        super(String.format("Validation failed for field '%s': %s", fieldName, message));
        this.fieldName = fieldName;
    }

    public String getFieldName() {
        return fieldName;
    }
}
