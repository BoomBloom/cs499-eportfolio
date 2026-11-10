package com.grandstrand.contact.repository;

import com.grandstrand.contact.model.Contact;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Objects;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ConcurrentMap;

/**
 * Thread-safe, non-blocking in-memory implementation of {@link ContactRepository}.
 * <p>
 * Utilizes a {@link ConcurrentHashMap} to provide thread safety and high throughput
 * under multi-threaded read/write workloads without explicit global locks.
 * </p>
 */
public class ConcurrentMapContactRepository implements ContactRepository {

    private final ConcurrentMap<String, Contact> storage = new ConcurrentHashMap<>();

    @Override
    public Contact save(Contact contact) {
        Objects.requireNonNull(contact, "Contact cannot be null.");
        storage.put(contact.getContactId(), contact);
        return contact;
    }

    @Override
    public Optional<Contact> findById(String contactId) {
        if (contactId == null) {
            return Optional.empty();
        }
        return Optional.ofNullable(storage.get(contactId));
    }

    @Override
    public List<Contact> findAll() {
        return Collections.unmodifiableList(new ArrayList<>(storage.values()));
    }

    @Override
    public boolean deleteById(String contactId) {
        if (contactId == null) {
            return false;
        }
        return storage.remove(contactId) != null;
    }

    @Override
    public boolean existsById(String contactId) {
        if (contactId == null) {
            return false;
        }
        return storage.containsKey(contactId);
    }

    @Override
    public long count() {
        return storage.size();
    }

    @Override
    public void clear() {
        storage.clear();
    }
}
