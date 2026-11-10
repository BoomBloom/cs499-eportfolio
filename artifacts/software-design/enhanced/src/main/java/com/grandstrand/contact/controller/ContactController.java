package com.grandstrand.contact.controller;

import com.grandstrand.contact.dto.ContactRequestDTO;
import com.grandstrand.contact.dto.ContactResponseDTO;
import com.grandstrand.contact.exception.ContactException;
import com.grandstrand.contact.exception.ContactNotFoundException;
import com.grandstrand.contact.exception.DuplicateContactException;
import com.grandstrand.contact.exception.ValidationException;
import com.grandstrand.contact.model.Contact;
import com.grandstrand.contact.service.ContactService;

import java.util.List;
import java.util.Objects;
import java.util.stream.Collectors;

/**
 * REST-style Controller layer providing a decoupled API interface for Contact management.
 * <p>
 * Handles incoming DTO requests, delegates business operations to {@link ContactService},
 * and maps domain exceptions to structured {@link ApiResponse} models.
 * </p>
 */
public class ContactController {

    private final ContactService contactService;

    public ContactController(ContactService contactService) {
        this.contactService = Objects.requireNonNull(contactService, "ContactService cannot be null.");
    }

    /**
     * Endpoint for creating a new Contact.
     *
     * @param request the contact request DTO
     * @return API response containing the created contact DTO or error details
     */
    public ApiResponse<ContactResponseDTO> createContact(ContactRequestDTO request) {
        try {
            ContactResponseDTO response = contactService.createContact(request);
            return ApiResponse.success(201, "Contact created successfully", response);
        } catch (DuplicateContactException e) {
            return ApiResponse.error(409, e.getMessage());
        } catch (ValidationException e) {
            return ApiResponse.error(400, e.getMessage());
        } catch (Exception e) {
            return ApiResponse.error(500, "Internal server error: " + e.getMessage());
        }
    }

    /**
     * Endpoint for retrieving a contact by ID.
     *
     * @param contactId the unique ID
     * @return API response containing the contact DTO or error details
     */
    public ApiResponse<ContactResponseDTO> getContact(String contactId) {
        try {
            Contact contact = contactService.getContact(contactId);
            return ApiResponse.success(200, "Contact retrieved", ContactResponseDTO.fromDomain(contact, "FOUND"));
        } catch (ContactNotFoundException e) {
            return ApiResponse.error(404, e.getMessage());
        } catch (ValidationException e) {
            return ApiResponse.error(400, e.getMessage());
        } catch (Exception e) {
            return ApiResponse.error(500, "Internal server error: " + e.getMessage());
        }
    }

    /**
     * Endpoint for listing all contacts.
     *
     * @return API response containing a list of contact DTOs
     */
    public ApiResponse<List<ContactResponseDTO>> getAllContacts() {
        try {
            List<ContactResponseDTO> list = contactService.getAllContacts().stream()
                    .map(c -> ContactResponseDTO.fromDomain(c, "ACTIVE"))
                    .collect(Collectors.toList());
            return ApiResponse.success(200, "Contacts retrieved successfully", list);
        } catch (Exception e) {
            return ApiResponse.error(500, "Internal server error: " + e.getMessage());
        }
    }

    /**
     * Endpoint for updating an existing contact.
     *
     * @param contactId the contact ID
     * @param request   the update payload
     * @return API response containing updated contact DTO
     */
    public ApiResponse<ContactResponseDTO> updateContact(String contactId, ContactRequestDTO request) {
        try {
            ContactResponseDTO response = contactService.updateContact(contactId, request);
            return ApiResponse.success(200, "Contact updated successfully", response);
        } catch (ContactNotFoundException e) {
            return ApiResponse.error(404, e.getMessage());
        } catch (ValidationException e) {
            return ApiResponse.error(400, e.getMessage());
        } catch (Exception e) {
            return ApiResponse.error(500, "Internal server error: " + e.getMessage());
        }
    }

    /**
     * Endpoint for deleting a contact by ID.
     *
     * @param contactId the contact ID
     * @return API response indicating deletion outcome
     */
    public ApiResponse<Void> deleteContact(String contactId) {
        try {
            contactService.deleteContact(contactId);
            return ApiResponse.success(200, "Contact deleted successfully", null);
        } catch (ContactNotFoundException e) {
            return ApiResponse.error(404, e.getMessage());
        } catch (ValidationException e) {
            return ApiResponse.error(400, e.getMessage());
        } catch (Exception e) {
            return ApiResponse.error(500, "Internal server error: " + e.getMessage());
        }
    }

    /**
     * Generic API response envelope standardizing status codes and payloads.
     *
     * @param <T> payload type
     */
    public static class ApiResponse<T> {
        private final int statusCode;
        private final String message;
        private final T data;
        private final boolean success;

        private ApiResponse(int statusCode, String message, T data, boolean success) {
            this.statusCode = statusCode;
            this.message = message;
            this.data = data;
            this.success = success;
        }

        public static <T> ApiResponse<T> success(int statusCode, String message, T data) {
            return new ApiResponse<>(statusCode, message, data, true);
        }

        public static <T> ApiResponse<T> error(int statusCode, String message) {
            return new ApiResponse<>(statusCode, message, null, false);
        }

        public int getStatusCode() {
            return statusCode;
        }

        public String getMessage() {
            return message;
        }

        public T getData() {
            return data;
        }

        public boolean isSuccess() {
            return success;
        }
    }
}
