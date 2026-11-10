package com.grandstrand.contact.repository;

import com.grandstrand.contact.model.Contact;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

import java.util.List;
import java.util.Optional;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

@DisplayName("ConcurrentMapContactRepository Tests")
class ConcurrentMapContactRepositoryTest {

    private ConcurrentMapContactRepository repository;

    @BeforeEach
    void setUp() {
        repository = new ConcurrentMapContactRepository();
    }

    private Contact createSampleContact(String id) {
        return Contact.builder()
                .contactId(id)
                .firstName("John")
                .lastName("Doe")
                .phone("5551234567")
                .address("100 Main St")
                .build();
    }

    @Test
    @DisplayName("Should save and retrieve contact by ID")
    void shouldSaveAndRetrieveContact() {
        Contact contact = createSampleContact("C001");
        repository.save(contact);

        Optional<Contact> found = repository.findById("C001");
        assertThat(found).isPresent().contains(contact);
        assertThat(repository.existsById("C001")).isTrue();
        assertThat(repository.count()).isEqualTo(1);
    }

    @Test
    @DisplayName("Should reject null contact on save")
    void shouldRejectNullContact() {
        assertThatThrownBy(() -> repository.save(null))
                .isInstanceOf(NullPointerException.class);
    }

    @Test
    @DisplayName("Should return empty optional when finding non-existent or null ID")
    void shouldHandleMissingIdGracefully() {
        assertThat(repository.findById("NON_EXIST")).isEmpty();
        assertThat(repository.findById(null)).isEmpty();
        assertThat(repository.existsById(null)).isFalse();
    }

    @Test
    @DisplayName("Should return all contacts as unmodifiable list")
    void shouldFindAllContacts() {
        repository.save(createSampleContact("C001"));
        repository.save(createSampleContact("C002"));

        List<Contact> all = repository.findAll();
        assertThat(all).hasSize(2);

        // Attempting to mutate returned list directly must fail
        assertThatThrownBy(() -> all.add(createSampleContact("C003")))
                .isInstanceOf(UnsupportedOperationException.class);
    }

    @Test
    @DisplayName("Should delete existing contact and return true; false for missing")
    void shouldDeleteContactCorrectly() {
        repository.save(createSampleContact("C001"));

        boolean deleted = repository.deleteById("C001");
        assertThat(deleted).isTrue();
        assertThat(repository.findById("C001")).isEmpty();
        assertThat(repository.count()).isZero();

        // Deleting non-existent ID
        boolean secondDelete = repository.deleteById("C001");
        assertThat(secondDelete).isFalse();

        // Deleting null ID
        assertThat(repository.deleteById(null)).isFalse();
    }

    @Test
    @DisplayName("Should clear all records")
    void shouldClearRepository() {
        repository.save(createSampleContact("C001"));
        repository.save(createSampleContact("C002"));
        assertThat(repository.count()).isEqualTo(2);

        repository.clear();
        assertThat(repository.count()).isZero();
        assertThat(repository.findAll()).isEmpty();
    }

    @Test
    @DisplayName("Concurrency: Should handle concurrent writes and reads without data races")
    void shouldSupportHighConcurrencyWithoutRaceConditions() throws InterruptedException {
        int threadCount = 30;
        int operationsPerThread = 20;
        ExecutorService executor = Executors.newFixedThreadPool(threadCount);
        CountDownLatch startLatch = new CountDownLatch(1);
        CountDownLatch completionLatch = new CountDownLatch(threadCount);
        AtomicInteger successCounter = new AtomicInteger(0);

        for (int i = 0; i < threadCount; i++) {
            final int threadId = i;
            executor.submit(() -> {
                try {
                    startLatch.await(); // Synchronize all threads to fire simultaneously
                    for (int j = 0; j < operationsPerThread; j++) {
                        String id = String.format("T%02d_%04d", threadId, j);
                        Contact contact = Contact.builder()
                                .contactId(id)
                                .firstName("Worker")
                                .lastName("Thread")
                                .phone("1234567890")
                                .address("Parallel Lane " + threadId)
                                .build();
                        repository.save(contact);
                        if (repository.findById(id).isPresent()) {
                            successCounter.incrementAndGet();
                        }
                    }
                } catch (Exception e) {
                    e.printStackTrace();
                } finally {
                    completionLatch.countDown();
                }
            });
        }

        startLatch.countDown(); // Release the latch
        boolean completed = completionLatch.await(5, TimeUnit.SECONDS);
        executor.shutdown();

        assertThat(completed).isTrue();
        int expectedTotal = threadCount * operationsPerThread;
        assertThat(repository.count()).isEqualTo(expectedTotal);
        assertThat(successCounter.get()).isEqualTo(expectedTotal);
    }
}
