package com.grandstrand.contact.service;

import com.grandstrand.contact.dto.ContactRequestDTO;
import com.grandstrand.contact.dto.ContactResponseDTO;
import com.grandstrand.contact.exception.ContactNotFoundException;
import com.grandstrand.contact.exception.DuplicateContactException;
import com.grandstrand.contact.exception.ValidationException;
import com.grandstrand.contact.model.Contact;
import com.grandstrand.contact.repository.ContactRepository;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.ArgumentCaptor;
import org.mockito.Captor;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import java.util.List;
import java.util.Optional;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.lenient;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import org.mockito.quality.Strictness;
import org.mockito.junit.jupiter.MockitoSettings;

@ExtendWith(MockitoExtension.class)
@MockitoSettings(strictness = Strictness.LENIENT)
@DisplayName("ContactService Unit Tests (Mockito Isolated)")
class ContactServiceTest {

    @Mock
    private ContactRepository repository;

    @InjectMocks
    private ContactService contactService;

    @Captor
    private ArgumentCaptor<Contact> contactCaptor;

    private Contact sampleContact;

    @BeforeEach
    void setUp() {
        sampleContact = Contact.builder()
                .contactId("C1001")
                .firstName("Ada")
                .lastName("Lovelace")
                .phone("1234567890")
                .address("12 Babbage Way, London")
                .build();
    }

    @Test
    @DisplayName("Constructor should throw NPE when repository is null")
    void constructorShouldRejectNullRepository() {
        assertThatThrownBy(() -> new ContactService(null))
                .isInstanceOf(NullPointerException.class);
    }

    @Nested
    @DisplayName("Contact Addition Tests")
    class AddContactTests {

        @Test
        @DisplayName("Should successfully add contact when ID is unique")
        void shouldAddContactSuccessfully() {
            when(repository.existsById("C1001")).thenReturn(false);
            when(repository.save(any(Contact.class))).thenReturn(sampleContact);

            contactService.addContact(sampleContact);

            verify(repository).existsById("C1001");
            verify(repository).save(contactCaptor.capture());
            Contact captured = contactCaptor.getValue();
            assertThat(captured.getContactId()).isEqualTo("C1001");
            assertThat(captured.getFirstName()).isEqualTo("Ada");
        }

        @Test
        @DisplayName("Should throw DuplicateContactException if contact ID exists")
        void shouldRejectDuplicateContact() {
            when(repository.existsById("C1001")).thenReturn(true);

            assertThatThrownBy(() -> contactService.addContact(sampleContact))
                    .isInstanceOf(DuplicateContactException.class)
                    .hasMessageContaining("C1001");

            verify(repository, never()).save(any());
        }

        @Test
        @DisplayName("Should throw ValidationException if contact is null")
        void shouldRejectNullContact() {
            assertThatThrownBy(() -> contactService.addContact(null))
                    .isInstanceOf(ValidationException.class)
                    .hasMessageContaining("contact");
        }

        @Test
        @DisplayName("Should create contact via DTO and return response DTO")
        void shouldCreateContactViaDTO() {
            ContactRequestDTO request = new ContactRequestDTO("C1002", "Grace", "Hopper", "9876543210", "45 Arlington Blvd");
            when(repository.existsById("C1002")).thenReturn(false);
            when(repository.save(any(Contact.class))).thenAnswer(invocation -> invocation.getArgument(0));

            ContactResponseDTO response = contactService.createContact(request);

            assertThat(response).isNotNull();
            assertThat(response.getContactId()).isEqualTo("C1002");
            assertThat(response.getFirstName()).isEqualTo("Grace");
            assertThat(response.getStatus()).isEqualTo("CREATED");
            verify(repository).save(any(Contact.class));
        }

        @Test
        @DisplayName("Should reject null createContact request")
        void shouldRejectNullCreateRequest() {
            assertThatThrownBy(() -> contactService.createContact(null))
                    .isInstanceOf(ValidationException.class);
        }

        @Test
        @DisplayName("Should reject createContact DTO when ID already exists")
        void shouldRejectDuplicateInCreateContactDTO() {
            ContactRequestDTO request = new ContactRequestDTO("C1001", "Grace", "Hopper", "9876543210", "45 Arlington Blvd");
            when(repository.existsById("C1001")).thenReturn(true);

            assertThatThrownBy(() -> contactService.createContact(request))
                    .isInstanceOf(DuplicateContactException.class);
        }
    }

    @Nested
    @DisplayName("Contact Retrieval Tests")
    class GetContactTests {

        @Test
        @DisplayName("Should return contact when found in repository")
        void shouldReturnContactWhenFound() {
            when(repository.findById("C1001")).thenReturn(Optional.of(sampleContact));

            Contact found = contactService.getContact("C1001");

            assertThat(found).isEqualTo(sampleContact);
            verify(repository).findById("C1001");
        }

        @Test
        @DisplayName("Should throw ContactNotFoundException when ID does not exist")
        void shouldThrowExceptionWhenNotFound() {
            when(repository.findById("MISSING")).thenReturn(Optional.empty());

            assertThatThrownBy(() -> contactService.getContact("MISSING"))
                    .isInstanceOf(ContactNotFoundException.class)
                    .hasMessageContaining("MISSING");
        }

        @Test
        @DisplayName("Should throw ValidationException when query ID is null or empty")
        void shouldRejectNullOrEmptyId() {
            assertThatThrownBy(() -> contactService.getContact(null))
                    .isInstanceOf(ValidationException.class);
            assertThatThrownBy(() -> contactService.getContact("   "))
                    .isInstanceOf(ValidationException.class);
        }

        @Test
        @DisplayName("Should return all contacts from repository")
        void shouldReturnAllContacts() {
            when(repository.findAll()).thenReturn(List.of(sampleContact));

            List<Contact> all = contactService.getAllContacts();

            assertThat(all).hasSize(1);
            assertThat(all.get(0)).isEqualTo(sampleContact);
        }
    }

    @Nested
    @DisplayName("Contact Deletion Tests")
    class DeleteContactTests {

        @Test
        @DisplayName("Should delete contact when ID exists")
        void shouldDeleteExistingContact() {
            when(repository.existsById("C1001")).thenReturn(true);
            when(repository.deleteById("C1001")).thenReturn(true);

            contactService.deleteContact("C1001");

            verify(repository).deleteById("C1001");
        }

        @Test
        @DisplayName("Should throw ContactNotFoundException when deleting non-existent ID")
        void shouldThrowExceptionWhenDeletingNonExistent() {
            when(repository.existsById("MISSING")).thenReturn(false);

            assertThatThrownBy(() -> contactService.deleteContact("MISSING"))
                    .isInstanceOf(ContactNotFoundException.class);

            verify(repository, never()).deleteById(any());
        }

        @Test
        @DisplayName("Should reject null or blank ID on delete")
        void shouldRejectNullOrBlankIdOnDelete() {
            assertThatThrownBy(() -> contactService.deleteContact(null))
                    .isInstanceOf(ValidationException.class);
            assertThatThrownBy(() -> contactService.deleteContact("   "))
                    .isInstanceOf(ValidationException.class);
        }
    }

    @Nested
    @DisplayName("Immutable Field Update Tests (toBuilder)")
    class UpdateFieldTests {

        @BeforeEach
        void mockExistingContact() {
            when(repository.findById("C1001")).thenReturn(Optional.of(sampleContact));
            lenient().when(repository.save(any(Contact.class))).thenAnswer(invocation -> invocation.getArgument(0));
        }

        @Test
        @DisplayName("Should update first name and persist new immutable Contact")
        void shouldUpdateFirstName() {
            Contact updated = contactService.updateFirstName("C1001", "Augusta");

            assertThat(updated.getFirstName()).isEqualTo("Augusta");
            assertThat(updated.getLastName()).isEqualTo(sampleContact.getLastName());
            verify(repository).save(contactCaptor.capture());
            assertThat(contactCaptor.getValue().getFirstName()).isEqualTo("Augusta");
        }

        @Test
        @DisplayName("Should update last name and persist new immutable Contact")
        void shouldUpdateLastName() {
            Contact updated = contactService.updateLastName("C1001", "Byron");

            assertThat(updated.getLastName()).isEqualTo("Byron");
            assertThat(updated.getFirstName()).isEqualTo(sampleContact.getFirstName());
            verify(repository).save(contactCaptor.capture());
            assertThat(contactCaptor.getValue().getLastName()).isEqualTo("Byron");
        }

        @Test
        @DisplayName("Should update phone and persist new immutable Contact")
        void shouldUpdatePhone() {
            Contact updated = contactService.updatePhone("C1001", "5559998888");

            assertThat(updated.getPhone()).isEqualTo("5559998888");
            verify(repository).save(contactCaptor.capture());
            assertThat(contactCaptor.getValue().getPhone()).isEqualTo("5559998888");
        }

        @Test
        @DisplayName("Should update address and persist new immutable Contact")
        void shouldUpdateAddress() {
            Contact updated = contactService.updateAddress("C1001", "99 Innovation Park");

            assertThat(updated.getAddress()).isEqualTo("99 Innovation Park");
            verify(repository).save(contactCaptor.capture());
            assertThat(contactCaptor.getValue().getAddress()).isEqualTo("99 Innovation Park");
        }

        @Test
        @DisplayName("Should update via DTO preserving untouched fields")
        void shouldUpdateViaDTO() {
            ContactRequestDTO updateRequest = new ContactRequestDTO(null, "NewName", null, null, null);

            ContactResponseDTO response = contactService.updateContact("C1001", updateRequest);

            assertThat(response.getFirstName()).isEqualTo("NewName");
            assertThat(response.getLastName()).isEqualTo(sampleContact.getLastName());
            assertThat(response.getStatus()).isEqualTo("UPDATED");
        }

        @Test
        @DisplayName("Should update all fields via DTO")
        void shouldUpdateAllFieldsViaDTO() {
            ContactRequestDTO updateRequest = new ContactRequestDTO(null, "NewFirst", "NewLast", "5551112222", "NewAddress 123");

            ContactResponseDTO response = contactService.updateContact("C1001", updateRequest);

            assertThat(response.getFirstName()).isEqualTo("NewFirst");
            assertThat(response.getLastName()).isEqualTo("NewLast");
            assertThat(response.getPhone()).isEqualTo("5551112222");
            assertThat(response.getAddress()).isEqualTo("NewAddress 123");
        }

        @Test
        @DisplayName("Should reject null updateContact request")
        void shouldRejectNullUpdateRequest() {
            assertThatThrownBy(() -> contactService.updateContact("C1001", null))
                    .isInstanceOf(ValidationException.class);
        }

        @Test
        @DisplayName("Should reject null contactId on updateContact")
        void shouldRejectNullContactIdOnUpdateDTO() {
            ContactRequestDTO updateRequest = new ContactRequestDTO();
            assertThatThrownBy(() -> contactService.updateContact(null, updateRequest))
                    .isInstanceOf(ValidationException.class);
        }

        @Test
        @DisplayName("Should throw ValidationException when updating phone with invalid format")
        void shouldRejectInvalidPhoneOnUpdate() {
            assertThatThrownBy(() -> contactService.updatePhone("C1001", "123"))
                    .isInstanceOf(ValidationException.class);

            verify(repository, never()).save(any());
        }
    }
}
