package com.grandstrand.contact.controller;

import com.grandstrand.contact.dto.ContactRequestDTO;
import com.grandstrand.contact.dto.ContactResponseDTO;
import com.grandstrand.contact.model.Contact;
import com.grandstrand.contact.repository.ConcurrentMapContactRepository;
import com.grandstrand.contact.service.ContactService;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import java.util.List;

import static org.assertj.core.api.Assertions.assertThat;

@DisplayName("ContactController REST Boundary Tests")
class ContactControllerTest {

    private ContactController controller;
    private ConcurrentMapContactRepository repository;
    private ContactService service;

    @BeforeEach
    void setUp() {
        repository = new ConcurrentMapContactRepository();
        service = new ContactService(repository);
        controller = new ContactController(service);
    }

    private ContactRequestDTO createValidRequest(String id) {
        return new ContactRequestDTO(id, "Katherine", "Johnson", "7575551212", "NASA Langley Center");
    }

    @Test
    @DisplayName("POST /contacts: Should return 201 Created on valid submission")
    void shouldCreateContactSuccessfully() {
        ContactRequestDTO request = createValidRequest("C2001");

        ContactController.ApiResponse<ContactResponseDTO> response = controller.createContact(request);

        assertThat(response.isSuccess()).isTrue();
        assertThat(response.getStatusCode()).isEqualTo(201);
        assertThat(response.getData().getContactId()).isEqualTo("C2001");
        assertThat(response.getData().getStatus()).isEqualTo("CREATED");
    }

    @Test
    @DisplayName("POST /contacts: Should return 409 Conflict when ID already exists")
    void shouldReturnConflictOnDuplicate() {
        controller.createContact(createValidRequest("C2001"));

        ContactController.ApiResponse<ContactResponseDTO> duplicateResponse = controller.createContact(createValidRequest("C2001"));

        assertThat(duplicateResponse.isSuccess()).isFalse();
        assertThat(duplicateResponse.getStatusCode()).isEqualTo(409);
        assertThat(duplicateResponse.getMessage()).contains("already exists");
    }

    @Test
    @DisplayName("POST /contacts: Should return 400 Bad Request on validation failure")
    void shouldReturnBadRequestOnInvalidData() {
        ContactRequestDTO invalid = new ContactRequestDTO("C2001", "NameWayTooLongForConstraint", "Johnson", "123", "Addr");

        ContactController.ApiResponse<ContactResponseDTO> response = controller.createContact(invalid);

        assertThat(response.isSuccess()).isFalse();
        assertThat(response.getStatusCode()).isEqualTo(400);
        assertThat(response.getMessage()).contains("Validation failed");
    }

    @Test
    @DisplayName("GET /contacts/{id}: Should return 200 OK when contact exists")
    void shouldGetExistingContact() {
        controller.createContact(createValidRequest("C2001"));

        ContactController.ApiResponse<ContactResponseDTO> response = controller.getContact("C2001");

        assertThat(response.isSuccess()).isTrue();
        assertThat(response.getStatusCode()).isEqualTo(200);
        assertThat(response.getData().getFirstName()).isEqualTo("Katherine");
    }

    @Test
    @DisplayName("GET /contacts/{id}: Should return 404 Not Found when ID does not exist")
    void shouldReturnNotFoundForMissingContact() {
        ContactController.ApiResponse<ContactResponseDTO> response = controller.getContact("UNKNOWN");

        assertThat(response.isSuccess()).isFalse();
        assertThat(response.getStatusCode()).isEqualTo(404);
        assertThat(response.getMessage()).contains("not found");
    }

    @Test
    @DisplayName("GET /contacts: Should return 200 OK with list of all contacts")
    void shouldGetAllContacts() {
        controller.createContact(createValidRequest("C2001"));
        controller.createContact(createValidRequest("C2002"));

        ContactController.ApiResponse<List<ContactResponseDTO>> response = controller.getAllContacts();

        assertThat(response.isSuccess()).isTrue();
        assertThat(response.getStatusCode()).isEqualTo(200);
        assertThat(response.getData()).hasSize(2);
    }

    @Test
    @DisplayName("PUT /contacts/{id}: Should return 200 OK on successful update")
    void shouldUpdateContact() {
        controller.createContact(createValidRequest("C2001"));
        ContactRequestDTO update = new ContactRequestDTO(null, "Kate", null, null, null);

        ContactController.ApiResponse<ContactResponseDTO> response = controller.updateContact("C2001", update);

        assertThat(response.isSuccess()).isTrue();
        assertThat(response.getStatusCode()).isEqualTo(200);
        assertThat(response.getData().getFirstName()).isEqualTo("Kate");
        assertThat(response.getData().getLastName()).isEqualTo("Johnson"); // Unchanged
    }

    @Test
    @DisplayName("DELETE /contacts/{id}: Should return 200 OK on deletion; 404 if not found")
    void shouldDeleteContact() {
        controller.createContact(createValidRequest("C2001"));

        ContactController.ApiResponse<Void> deleteResponse = controller.deleteContact("C2001");
        assertThat(deleteResponse.isSuccess()).isTrue();
        assertThat(deleteResponse.getStatusCode()).isEqualTo(200);

        ContactController.ApiResponse<Void> secondDelete = controller.deleteContact("C2001");
        assertThat(secondDelete.isSuccess()).isFalse();
        assertThat(secondDelete.getStatusCode()).isEqualTo(404);
    }

    @Test
    @DisplayName("Validation failure on update should return 400 Bad Request")
    void shouldReturnBadRequestOnInvalidUpdate() {
        controller.createContact(createValidRequest("C2001"));
        ContactRequestDTO badUpdate = new ContactRequestDTO(null, null, null, "not-digits", null);

        ContactController.ApiResponse<ContactResponseDTO> response = controller.updateContact("C2001", badUpdate);

        assertThat(response.isSuccess()).isFalse();
        assertThat(response.getStatusCode()).isEqualTo(400);
    }

    @Test
    @DisplayName("DTO factory should return null when given null domain entity")
    void shouldHandleNullDomainEntityInResponseDTO() {
        assertThat(ContactResponseDTO.fromDomain(null, "TEST")).isNull();
    }

    @Test
    @DisplayName("DTO getters and setters should function correctly")
    void shouldVerifyDTOAccessors() {
        ContactRequestDTO dto = new ContactRequestDTO();
        dto.setContactId("C999");
        dto.setFirstName("Alice");
        dto.setLastName("Smith");
        dto.setPhone("1234567890");
        dto.setAddress("123 Test St");

        assertThat(dto.getContactId()).isEqualTo("C999");
        assertThat(dto.getFirstName()).isEqualTo("Alice");
        assertThat(dto.getLastName()).isEqualTo("Smith");
        assertThat(dto.getPhone()).isEqualTo("1234567890");
        assertThat(dto.getAddress()).isEqualTo("123 Test St");

        ContactResponseDTO resp = new ContactResponseDTO("C999", "Alice", "Smith", "1234567890", "123 Test St", "OK");
        assertThat(resp.getContactId()).isEqualTo("C999");
        assertThat(resp.getFirstName()).isEqualTo("Alice");
        assertThat(resp.getLastName()).isEqualTo("Smith");
        assertThat(resp.getPhone()).isEqualTo("1234567890");
        assertThat(resp.getAddress()).isEqualTo("123 Test St");
        assertThat(resp.getStatus()).isEqualTo("OK");
        assertThat(resp.getTimestamp()).isNotNull();
    }
}
