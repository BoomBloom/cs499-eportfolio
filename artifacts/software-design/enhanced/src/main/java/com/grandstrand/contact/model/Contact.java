package com.grandstrand.contact.model;

import com.grandstrand.contact.exception.ValidationException;

import java.util.Objects;
import java.util.regex.Pattern;

/**
 * Immutable domain entity representing a Contact in the Grand Strand Systems directory.
 * <p>
 * This class follows the Gang of Four (GoF) Builder pattern to guarantee that every
 * instantiated object is structurally valid, thread-safe, and immutable.
 * Public setter methods are intentionally omitted to prevent illegal state mutations.
 * In-place field updates are achieved via the {@link #toBuilder()} copy-builder method.
 * </p>
 *
 * Preconditions and Invariants:
 * <ul>
 *   <li>contactId: Non-null, non-empty, maximum 10 characters, immutable once assigned.</li>
 *   <li>firstName: Non-null, non-empty, maximum 10 characters.</li>
 *   <li>lastName: Non-null, non-empty, maximum 10 characters.</li>
 *   <li>phone: Non-null, exactly 10 numeric digits.</li>
 *   <li>address: Non-null, non-empty, maximum 30 characters.</li>
 * </ul>
 */
public final class Contact {

    private static final Pattern PHONE_PATTERN = Pattern.compile("^\\d{10}$");
    private static final int MAX_ID_LENGTH = 10;
    private static final int MAX_NAME_LENGTH = 10;
    private static final int MAX_ADDRESS_LENGTH = 30;

    private final String contactId;
    private final String firstName;
    private final String lastName;
    private final String phone;
    private final String address;

    /**
     * Package-private constructor invoked exclusively by the Builder.
     *
     * @param builder the builder containing validated contact fields
     */
    Contact(Builder builder) {
        this.contactId = builder.contactId;
        this.firstName = builder.firstName;
        this.lastName = builder.lastName;
        this.phone = builder.phone;
        this.address = builder.address;
    }

    /**
     * Returns a new Builder instance for creating a Contact.
     *
     * @return a fresh {@link Builder}
     */
    public static Builder builder() {
        return new Builder();
    }

    /**
     * Creates a new Builder pre-populated with the state of this Contact instance.
     * <p>
     * This provides the "copy-builder" mutation workflow, allowing callers to produce
     * an updated immutable Contact while strictly preventing external state tampering
     * and maintaining the immutability of the {@code contactId}.
     * </p>
     *
     * @return a {@link Builder} initialized with this Contact's properties
     */
    public Builder toBuilder() {
        return new Builder()
                .contactId(this.contactId)
                .firstName(this.firstName)
                .lastName(this.lastName)
                .phone(this.phone)
                .address(this.address);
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

    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (o == null || getClass() != o.getClass()) return false;
        Contact contact = (Contact) o;
        return Objects.equals(contactId, contact.contactId) &&
                Objects.equals(firstName, contact.firstName) &&
                Objects.equals(lastName, contact.lastName) &&
                Objects.equals(phone, contact.phone) &&
                Objects.equals(address, contact.address);
    }

    @Override
    public int hashCode() {
        return Objects.hash(contactId, firstName, lastName, phone, address);
    }

    @Override
    public String toString() {
        return "Contact{" +
                "contactId='" + contactId + '\'' +
                ", firstName='" + firstName + '\'' +
                ", lastName='" + lastName + '\'' +
                ", phone='" + (phone != null && phone.length() == 10 ? phone.substring(0, 3) + "-***-" + phone.substring(6) : "INVALID") + '\'' +
                ", address='" + address + '\'' +
                '}';
    }

    /**
     * Fluent Builder for constructing validated, immutable {@link Contact} objects.
     */
    public static class Builder {
        private String contactId;
        private String firstName;
        private String lastName;
        private String phone;
        private String address;

        public Builder() {
        }

        public Builder contactId(String contactId) {
            this.contactId = contactId;
            return this;
        }

        public Builder firstName(String firstName) {
            this.firstName = firstName;
            return this;
        }

        public Builder lastName(String lastName) {
            this.lastName = lastName;
            return this;
        }

        public Builder phone(String phone) {
            this.phone = phone;
            return this;
        }

        public Builder address(String address) {
            this.address = address;
            return this;
        }

        /**
         * Validates all preconditions and constructs a new immutable {@link Contact}.
         *
         * @return a verified, immutable Contact instance
         * @throws ValidationException if any boundary constraints are violated
         */
        public Contact build() {
            validateContactId(this.contactId);
            validateFirstName(this.firstName);
            validateLastName(this.lastName);
            validatePhone(this.phone);
            validateAddress(this.address);

            return new Contact(this);
        }

        private static void validateContactId(String id) {
            if (id == null || id.trim().isEmpty()) {
                throw new ValidationException("contactId", "Contact ID cannot be null or empty.");
            }
            if (id.length() > MAX_ID_LENGTH) {
                throw new ValidationException("contactId", "Contact ID cannot exceed " + MAX_ID_LENGTH + " characters (was " + id.length() + ").");
            }
        }

        private static void validateFirstName(String name) {
            if (name == null || name.trim().isEmpty()) {
                throw new ValidationException("firstName", "First name cannot be null or empty.");
            }
            if (name.length() > MAX_NAME_LENGTH) {
                throw new ValidationException("firstName", "First name cannot exceed " + MAX_NAME_LENGTH + " characters (was " + name.length() + ").");
            }
        }

        private static void validateLastName(String name) {
            if (name == null || name.trim().isEmpty()) {
                throw new ValidationException("lastName", "Last name cannot be null or empty.");
            }
            if (name.length() > MAX_NAME_LENGTH) {
                throw new ValidationException("lastName", "Last name cannot exceed " + MAX_NAME_LENGTH + " characters (was " + name.length() + ").");
            }
        }

        private static void validatePhone(String phone) {
            if (phone == null) {
                throw new ValidationException("phone", "Phone number cannot be null.");
            }
            if (!PHONE_PATTERN.matcher(phone).matches()) {
                throw new ValidationException("phone", "Phone number must be exactly 10 numeric digits.");
            }
        }

        private static void validateAddress(String addr) {
            if (addr == null || addr.trim().isEmpty()) {
                throw new ValidationException("address", "Address cannot be null or empty.");
            }
            if (addr.length() > MAX_ADDRESS_LENGTH) {
                throw new ValidationException("address", "Address cannot exceed " + MAX_ADDRESS_LENGTH + " characters (was " + addr.length() + ").");
            }
        }
    }
}
