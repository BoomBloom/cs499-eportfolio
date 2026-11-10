# Grand Strand Systems: Contact Service (Enhanced Architecture)
**CS 499 Computer Science Capstone — Milestone Two: Software Design and Engineering**  
**Student:** Mohannad Abuimeish  
**Institution:** Southern New Hampshire University  

---

## 1. Project Overview & Architectural Evolution
This repository contains the production-grade, enterprise-enhanced **Contact Service** backend module, originally developed in **CS 320: Software Testing, Automation, and Quality Assurance**. 

In its original academic form, the system was a monolithic, procedural Java implementation with tightly coupled business and persistence logic, unprotected mutable entity state via public setters, primitive non-thread-safe collections (`HashMap`), and legacy testing infrastructure.

To meet modern enterprise software engineering standards, this artifact was re-engineered adhering to the **Controller-Service-Repository multi-tier architectural pattern**, incorporating Gang of Four (**GoF**) design patterns, thread-safe non-blocking concurrent storage, defensive fail-fast pre-condition validation, and a modernized automated test suite powered by **JUnit 5 (Jupiter)**, **Mockito**, and **AssertJ**.

---

## 2. Key Software Design & Engineering Enhancements

```
+------------------------------------------------------------------------------------+
|                               PRESENTATION / API LAYER                             |
|  ContactController (REST Boundary, ApiResponse Envelope, HTTP Status Mappings)     |
+------------------------------------------------------------------------------------+
                                         |
                                         v
+------------------------------------------------------------------------------------+
|                                  BUSINESS LAYER                                    |
|  ContactService (Business Logic, Invariant Enforcement, Copy-Builder Updates)       |
+------------------------------------------------------------------------------------+
                   |                                             |
                   v                                             v
+---------------------------------------+     +--------------------------------------+
|             DOMAIN MODEL              |     |          PERSISTENCE LAYER           |
|  Contact (Immutable Value Object)     |     |  ContactRepository (Interface)       |
|  Contact.Builder (GoF Creational)     |     |  ConcurrentMapContactRepository      |
|  toBuilder() Mutation Workflow        |     |  (Thread-Safe ConcurrentHashMap)     |
+---------------------------------------+     +--------------------------------------+
```

### A. Architectural Decoupling (Controller-Service-Repository)
* **Separation of Concerns:** Distinct operational boundaries isolate presentation/transport protocols (`ContactController`), business invariant verification (`ContactService`), and data access mechanics (`ContactRepository`).
* **Dependency Inversion Principle (DIP):** `ContactService` depends on the `ContactRepository` abstraction rather than concrete storage details, injected via constructor dependency injection.

### B. Gang of Four (GoF) Builder Pattern & Defensive Programming
* **Creational Safety:** All domain entity instance variables (`contactId`, `firstName`, `lastName`, `phone`, `address`) are declared `private final`. The primary constructor is package-private, requiring all instantiations to pass through `Contact.Builder`.
* **Fail-Fast Boundary Validation:** The Builder enforces strict constraints at construction time:
  * `contactId`: Non-null, non-blank, max 10 characters (immutable identity).
  * `firstName`: Non-null, non-blank, max 10 characters.
  * `lastName`: Non-null, non-blank, max 10 characters.
  * `phone`: Non-null, exactly 10 digits (`^\d{10}$`), rejecting symbols, letters, and invalid lengths.
  * `address`: Non-null, non-blank, max 30 characters.
* **Domain Exception Hierarchy:** Replaced generic runtime exceptions with specific, strongly-typed domain exceptions: `ValidationException`, `DuplicateContactException`, and `ContactNotFoundException`.

### C. Immutability & Copy-Builder Mutation Workflow
* **Elimination of Public Setters:** Removed all public setter methods to prevent unauthorized or accidental state mutations across asynchronous threads.
* **Copy-Builder (`toBuilder()`):** Field updates clone the existing entity state into a pre-populated builder, apply verified changes, and return a brand-new immutable `Contact` instance while guaranteeing that `contactId` remains strictly immutable.

### D. Thread-Safe Concurrent Repository
* **Non-Blocking Concurrency:** Replaced procedural `HashMap` with `ConcurrentMapContactRepository` backed by `ConcurrentHashMap`, guaranteeing high-throughput, thread-safe CRUD operations without deadlocks or `ConcurrentModificationException` under heavy multi-threaded workloads.

### E. Modern Automated Testing Suite (JUnit 5 + Mockito)
* **JUnit 5 (Jupiter):** Leverages modern lifecycle annotations, `@Nested` test classes, and `@ParameterizedTest` with `@ValueSource` and `@NullAndEmptySource` to test boundary values and equivalence partitions.
* **Mockito Isolation:** Uses `@ExtendWith(MockitoExtension.class)`, `@Mock`, `@InjectMocks`, and `ArgumentCaptor<Contact>` to verify service behavior in complete isolation from storage mechanisms.
* **Concurrency Stress Testing:** Validates multi-threaded repository access across 30 concurrent worker threads executing simultaneous read/write cycles using `CountDownLatch`.

---

## 3. Before vs. After Architectural Comparison

| Dimension | Baseline Implementation (CS 320) | Enhanced Implementation (CS 499) |
|---|---|---|
| **Architecture** | Monolithic, procedural single-package | Decoupled Controller-Service-Repository multi-tier |
| **Object Mutability** | Mutable state exposed via public setters | 100% Immutable with `private final` fields |
| **Creational Pattern** | Telescoping parameter constructors | GoF Fluent Builder with fail-fast defensive guards |
| **Field Updates** | Direct in-place field mutation | Copy-builder `toBuilder()` returning new immutable instance |
| **Data Persistence** | Non-thread-safe raw `HashMap` | Interface abstraction + `ConcurrentHashMap` |
| **Exception Handling**| Generic `IllegalArgumentException` | Structured domain hierarchy (`ValidationException`, etc.) |
| **Testing Suite** | JUnit 4 with rudimentary asserts | JUnit 5 Jupiter + Mockito doubles + Concurrency tests |
| **Test Coverage** | ~75% basic statement coverage | **93% instruction coverage**, **100% service coverage** (JaCoCo) |

---

## 4. Building and Running the Test Suite

### Prerequisites
* Java Development Kit (JDK) 17 or higher
* Apache Maven 3.8+

### Execution Commands

```bash
# Clean, compile, and execute all 77 automated test cases
mvn clean test

# Generate JaCoCo code coverage reports
mvn test jacoco:report

# Package the production JAR
mvn clean package
```

The HTML test coverage report will be available at:  
`target/site/jacoco/index.html`
