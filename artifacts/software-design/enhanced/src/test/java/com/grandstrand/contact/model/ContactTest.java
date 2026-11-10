package com.grandstrand.contact.model;

import com.grandstrand.contact.exception.ValidationException;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Nested;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.NullAndEmptySource;
import org.junit.jupiter.params.provider.ValueSource;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

@DisplayName("Contact Entity & Builder Unit Tests")
class ContactTest {

    private static final String VALID_ID = "C123456789";
    private static final String VALID_FIRST_NAME = "Alexander";
    private static final String VALID_LAST_NAME = "Hamilton";
    private static final String VALID_PHONE = "2125551234";
    private static final String VALID_ADDRESS = "57 Wall Street, New York, NY";

    private Contact createDefaultContact() {
        return Contact.builder()
                .contactId(VALID_ID)
                .firstName(VALID_FIRST_NAME)
                .lastName(VALID_LAST_NAME)
                .phone(VALID_PHONE)
                .address(VALID_ADDRESS)
                .build();
    }

    @Nested
    @DisplayName("Valid Instantiation Tests")
    class ValidInstantiationTests {

        @Test
        @DisplayName("Should build valid contact when all inputs satisfy constraints")
        void shouldBuildValidContact() {
            Contact contact = createDefaultContact();

            assertThat(contact).isNotNull();
            assertThat(contact.getContactId()).isEqualTo(VALID_ID);
            assertThat(contact.getFirstName()).isEqualTo(VALID_FIRST_NAME);
            assertThat(contact.getLastName()).isEqualTo(VALID_LAST_NAME);
            assertThat(contact.getPhone()).isEqualTo(VALID_PHONE);
            assertThat(contact.getAddress()).isEqualTo(VALID_ADDRESS);
        }

        @Test
        @DisplayName("Should build contact with boundary lengths: 10 chars name, 30 chars address")
        void shouldBuildAtExactBoundaries() {
            String tenCharName = "1234567890";
            String thirtyCharAddress = "123456789012345678901234567890";

            Contact contact = Contact.builder()
                    .contactId("ID_10CHARS")
                    .firstName(tenCharName)
                    .lastName(tenCharName)
                    .phone("1234567890")
                    .address(thirtyCharAddress)
                    .build();

            assertThat(contact.getFirstName()).hasSize(10);
            assertThat(contact.getLastName()).hasSize(10);
            assertThat(contact.getAddress()).hasSize(30);
        }
    }

    @Nested
    @DisplayName("Contact ID Validation Tests")
    class ContactIdValidationTests {

        @ParameterizedTest
        @NullAndEmptySource
        @ValueSource(strings = {"   ", "\t", "\n"})
        @DisplayName("Should reject null or blank contact ID")
        void shouldRejectNullOrBlankContactId(String invalidId) {
            assertThatThrownBy(() -> Contact.builder()
                    .contactId(invalidId)
                    .firstName(VALID_FIRST_NAME)
                    .lastName(VALID_LAST_NAME)
                    .phone(VALID_PHONE)
                    .address(VALID_ADDRESS)
                    .build())
                    .isInstanceOf(ValidationException.class)
                    .hasMessageContaining("contactId");
        }

        @Test
        @DisplayName("Should reject contact ID exceeding 10 characters")
        void shouldRejectLongContactId() {
            assertThatThrownBy(() -> Contact.builder()
                    .contactId("12345678901") // 11 characters
                    .firstName(VALID_FIRST_NAME)
                    .lastName(VALID_LAST_NAME)
                    .phone(VALID_PHONE)
                    .address(VALID_ADDRESS)
                    .build())
                    .isInstanceOf(ValidationException.class)
                    .hasMessageContaining("contactId");
        }
    }

    @Nested
    @DisplayName("First Name Validation Tests")
    class FirstNameValidationTests {

        @ParameterizedTest
        @NullAndEmptySource
        @ValueSource(strings = {"   ", "\t"})
        @DisplayName("Should reject null or blank first name")
        void shouldRejectNullOrBlankFirstName(String invalidName) {
            assertThatThrownBy(() -> Contact.builder()
                    .contactId(VALID_ID)
                    .firstName(invalidName)
                    .lastName(VALID_LAST_NAME)
                    .phone(VALID_PHONE)
                    .address(VALID_ADDRESS)
                    .build())
                    .isInstanceOf(ValidationException.class)
                    .hasMessageContaining("firstName");
        }

        @Test
        @DisplayName("Should reject first name exceeding 10 characters")
        void shouldRejectLongFirstName() {
            assertThatThrownBy(() -> Contact.builder()
                    .contactId(VALID_ID)
                    .firstName("Christopher") // 11 characters
                    .lastName(VALID_LAST_NAME)
                    .phone(VALID_PHONE)
                    .address(VALID_ADDRESS)
                    .build())
                    .isInstanceOf(ValidationException.class)
                    .hasMessageContaining("firstName");
        }
    }

    @Nested
    @DisplayName("Last Name Validation Tests")
    class LastNameValidationTests {

        @ParameterizedTest
        @NullAndEmptySource
        @ValueSource(strings = {"   ", "\t"})
        @DisplayName("Should reject null or blank last name")
        void shouldRejectNullOrBlankLastName(String invalidName) {
            assertThatThrownBy(() -> Contact.builder()
                    .contactId(VALID_ID)
                    .firstName(VALID_FIRST_NAME)
                    .lastName(invalidName)
                    .phone(VALID_PHONE)
                    .address(VALID_ADDRESS)
                    .build())
                    .isInstanceOf(ValidationException.class)
                    .hasMessageContaining("lastName");
        }

        @Test
        @DisplayName("Should reject last name exceeding 10 characters")
        void shouldRejectLongLastName() {
            assertThatThrownBy(() -> Contact.builder()
                    .contactId(VALID_ID)
                    .firstName(VALID_FIRST_NAME)
                    .lastName("Montgomerys") // 12 characters
                    .phone(VALID_PHONE)
                    .address(VALID_ADDRESS)
                    .build())
                    .isInstanceOf(ValidationException.class)
                    .hasMessageContaining("lastName");
        }
    }

    @Nested
    @DisplayName("Phone Number Validation Tests")
    class PhoneValidationTests {

        @Test
        @DisplayName("Should reject null phone number")
        void shouldRejectNullPhone() {
            assertThatThrownBy(() -> Contact.builder()
                    .contactId(VALID_ID)
                    .firstName(VALID_FIRST_NAME)
                    .lastName(VALID_LAST_NAME)
                    .phone(null)
                    .address(VALID_ADDRESS)
                    .build())
                    .isInstanceOf(ValidationException.class)
                    .hasMessageContaining("phone");
        }

        @ParameterizedTest
        @ValueSource(strings = {
                "123456789",       // 9 digits (too short)
                "12345678901",     // 11 digits (too long)
                "abcdefghij",      // 10 alphabetic
                "212-555-12",      // with dashes
                "(212)55512",      // with parens
                " 2125551234",     // leading whitespace
                "2125551234 ",     // trailing whitespace
                "212 555 12"       // spaces inside
        })
        @DisplayName("Should reject malformed phone numbers")
        void shouldRejectMalformedPhone(String malformedPhone) {
            assertThatThrownBy(() -> Contact.builder()
                    .contactId(VALID_ID)
                    .firstName(VALID_FIRST_NAME)
                    .lastName(VALID_LAST_NAME)
                    .phone(malformedPhone)
                    .address(VALID_ADDRESS)
                    .build())
                    .isInstanceOf(ValidationException.class)
                    .hasMessageContaining("phone");
        }
    }

    @Nested
    @DisplayName("Address Validation Tests")
    class AddressValidationTests {

        @ParameterizedTest
        @NullAndEmptySource
        @ValueSource(strings = {"   ", "\t"})
        @DisplayName("Should reject null or blank address")
        void shouldRejectNullOrBlankAddress(String invalidAddress) {
            assertThatThrownBy(() -> Contact.builder()
                    .contactId(VALID_ID)
                    .firstName(VALID_FIRST_NAME)
                    .lastName(VALID_LAST_NAME)
                    .phone(VALID_PHONE)
                    .address(invalidAddress)
                    .build())
                    .isInstanceOf(ValidationException.class)
                    .hasMessageContaining("address");
        }

        @Test
        @DisplayName("Should reject address exceeding 30 characters")
        void shouldRejectLongAddress() {
            assertThatThrownBy(() -> Contact.builder()
                    .contactId(VALID_ID)
                    .firstName(VALID_FIRST_NAME)
                    .lastName(VALID_LAST_NAME)
                    .phone(VALID_PHONE)
                    .address("1234567890123456789012345678901") // 31 characters
                    .build())
                    .isInstanceOf(ValidationException.class)
                    .hasMessageContaining("address");
        }
    }

    @Nested
    @DisplayName("Immutability & Copy-Builder Mutation Tests")
    class ImmutabilityAndMutationTests {

        @Test
        @DisplayName("toBuilder() should produce new instance with updated field while keeping original untouched")
        void shouldSupportCopyBuilderMutationWithoutModifyingOriginal() {
            Contact original = createDefaultContact();

            Contact modified = original.toBuilder()
                    .firstName("George")
                    .phone("9876543210")
                    .build();

            // Original must be strictly unchanged
            assertThat(original.getFirstName()).isEqualTo(VALID_FIRST_NAME);
            assertThat(original.getPhone()).isEqualTo(VALID_PHONE);

            // Modified must have new values but retain untouched fields
            assertThat(modified.getFirstName()).isEqualTo("George");
            assertThat(modified.getPhone()).isEqualTo("9876543210");
            assertThat(modified.getContactId()).isEqualTo(original.getContactId());
            assertThat(modified.getLastName()).isEqualTo(original.getLastName());
            assertThat(modified.getAddress()).isEqualTo(original.getAddress());

            // Instances must not be the same reference
            assertThat(modified).isNotSameAs(original);
        }

        @Test
        @DisplayName("toBuilder() updates must still enforce fail-fast validation constraints")
        void shouldEnforceValidationDuringMutation() {
            Contact original = createDefaultContact();

            assertThatThrownBy(() -> original.toBuilder().phone("not-a-number").build())
                    .isInstanceOf(ValidationException.class)
                    .hasMessageContaining("phone");
        }
    }

    @Nested
    @DisplayName("Object Identity & Formatting Tests")
    class ObjectIdentityTests {

        @Test
        @DisplayName("equals() and hashCode() should satisfy contract for identical data")
        void shouldSatisfyEqualsAndHashCodeContract() {
            Contact contact1 = createDefaultContact();
            Contact contact2 = createDefaultContact();

            assertThat(contact1).isEqualTo(contact2);
            assertThat(contact1.hashCode()).isEqualTo(contact2.hashCode());

            Contact different = contact1.toBuilder().firstName("Thomas").build();
            assertThat(contact1).isNotEqualTo(different);
            assertThat(contact1.hashCode()).isNotEqualTo(different.hashCode());
        }

        @Test
        @DisplayName("toString() should include contactId and mask sensitive phone digits")
        void shouldMaskPhoneInToString() {
            Contact contact = createDefaultContact();
            String str = contact.toString();

            assertThat(str).contains(VALID_ID);
            assertThat(str).contains("212-***-1234");
            assertThat(str).doesNotContain("2125551234");
        }
    }
}
