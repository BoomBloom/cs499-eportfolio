# CS 499 Milestone Two: Software Design and Engineering Enhancement Narrative
**Course:** CS 499 Computer Science Capstone  
**Institution:** Southern New Hampshire University  
**Student:** Mohannad Abuimeish  
**Date:** November 10, 2026  
**Artifact Origin:** CS 320 Software Testing, Automation, and Quality Assurance  
**Category:** Software Design & Engineering  

---

## 1. Artifact Description
The artifact selected for the Software Design and Engineering enhancement is the **Contact, Task, and Appointment Service Application**, originally developed in **CS 320: Software Testing, Automation, and Quality Assurance** in October 2024 (Abuimeish, 2026; SNHU, n.d.). The software was engineered as a core backend domain module responsible for managing contact records, tasks, and calendar appointments for Grand Strand Systems. In its baseline implementation, each contact entity maintained five core attributes: a unique ten-character alphanumeric contact identification number, a first name up to ten characters, a last name up to ten characters, a ten-digit numeric phone number, and a physical mailing address up to thirty characters in length.

In its original academic form, the application managed these entities entirely in memory using a monolithic service class that directly operated on primitive, non-thread-safe Java collections (specifically `java.util.HashMap` and `ArrayList`). The code was backed by a foundational suite of JUnit 4 unit tests verifying basic entity instantiation and rudimentary CRUD execution. While the artifact succeeded in satisfying the baseline academic specifications of CS 320, it exhibited fundamental architectural and design limitations that fall far short of modern enterprise software engineering standards: tight structural coupling between business logic and internal storage mechanisms, public setter methods that exposed domain objects to dangerous mutable state transitions, lack of a structured domain exception hierarchy, and a brittle test suite lacking mock test doubles or test isolation.

---

## 2. Justification of Artifact Inclusion and Detailed Improvements
I selected this artifact for inclusion in my professional ePortfolio because contact and entity lifecycle management represents a fundamental, ubiquitous challenge across commercial backend systems, enterprise customer relationship management (CRM) platforms, and distributed microservices (Abuimeish, 2026; Bloch, 2018; Gamma et al., 1994). Demonstrating the ability to transform a monolithic, tightly coupled procedural script into an extensible, thread-safe, and defensively protected multi-tier service directly highlights the core competencies expected of an enterprise software engineer.

To elevate this artifact to an industry-ready computing solution, I implemented four substantive enhancements in accordance with my capstone roadmap established during Module One (Abuimeish, 2026):

### A. Architectural Decoupling (Controller-Service-Repository Multi-Tier Pattern)
In the baseline artifact, `ContactService` directly instantiated and manipulated a private `HashMap<String, Contact>`, violating the Single Responsibility Principle (SRP) and the Dependency Inversion Principle (DIP). To resolve this architectural flaw, I decoupled the system into a professional, layered multi-tier architecture:
1. **Repository Abstraction:** I introduced a dedicated `ContactRepository` interface defining clean persistence contracts (`save`, `findById`, `findAll`, `deleteById`, `existsById`, `count`, and `clear`).
2. **Thread-Safe Concurrency:** I engineered a thread-safe, non-blocking repository implementation (`ConcurrentMapContactRepository`) backed by `java.util.concurrent.ConcurrentHashMap`.
3. **Dependency Injection:** At the service layer, `ContactService` now receives its repository via constructor dependency injection, entirely isolating business rules from underlying data access mechanics.
4. **Presentation & API Boundary:** I established a presentation/transport boundary by creating `ContactController` along with decoupled Data Transfer Objects (`ContactRequestDTO` and `ContactResponseDTO`) and a standardized `ApiResponse<T>` envelope, ensuring internal domain structures are never leaked directly to external API consumers.

### B. Gang of Four (GoF) Builder Creational Pattern and Defensive Invariant Enforcement
The original `Contact` entity relied on a telescoping constructor and mutable public setters, creating substantial risks of inconsistent object states and concurrent race condition vulnerabilities. I resolved this by applying the Gang of Four (GoF) Builder design pattern (Gamma et al., 1994; Bloch, 2018):
* All entity instance variables (`contactId`, `firstName`, `lastName`, `phone`, `address`) are declared `private final`.
* The primary constructor was made package-private, forcing all object instantiations to pass through a static nested `Contact.Builder`.
* Within this builder, I embedded comprehensive fail-fast defensive validation rules that enforce null and blank checks, string boundary length constraints, and strict regular expression pattern matching (`phone.matches("^\\d{10}$")`). These guards ensure that no `Contact` object can ever exist in an invalid, incomplete, or corrupted state.

### C. Object Immutability and the Copy-Builder ('toBuilder') Mutation Workflow
A critical engineering challenge in domain modeling is supporting entity field updates (such as updating a contact's phone number or address) without violating object immutability or re-introducing mutable setters. In traditional procedural systems, developers invoke setters, which breaks thread safety and invites race conditions in multi-threaded enterprise environments. 

To overcome this, I engineered a `toBuilder()` copy-builder mutation workflow within `Contact`. This method extracts the current entity state into a pre-populated builder, permits field-specific modifications subject to immediate validation, and produces a brand-new immutable `Contact` instance while strictly enforcing the immutability of the unique `contactId`. The service layer persists this newly produced instance, preserving complete thread safety and deterministic object state.

### D. Modern Automated Testing Suite (JUnit 5, Mockito, and Concurrency Verification)
I modernized the automated testing infrastructure from legacy JUnit 4 to **JUnit 5 (Jupiter)**, integrating **Mockito 5** for mock isolation and **AssertJ** for fluent, expressive assertions:
* **Boundary Value Analysis:** In `ContactTest`, I authored extensive parameterized test cases (`@ParameterizedTest` with `@ValueSource` and `@NullAndEmptySource`) to rigorously evaluate equivalence partitions and boundary value analysis (e.g., verifying that names at exactly 10 characters succeed while 11 characters fail, and verifying malformed phone numbers with letters or symbols are rejected).
* **Mock Isolation:** In `ContactServiceTest`, I utilized Mockito test doubles (`@Mock`, `@InjectMocks`, `ArgumentCaptor<Contact>`) to verify service business behaviors, exception propagation, and repository interactions in complete isolation from storage mechanics.
* **Concurrency Stress Testing:** In `ConcurrentMapContactRepositoryTest`, I implemented multi-threaded stress tests utilizing `java.util.concurrent.ExecutorService` and `CountDownLatch`, firing 30 concurrent worker threads executing 600 simultaneous read/write cycles to empirically prove that the system operates without data races, deadlocks, or `ConcurrentModificationException`.
* **Coverage Verification:** Across the entire enhanced project, 77 automated test cases pass with a **100% success rate**, achieving **93% instruction coverage**, **90% branch coverage**, and **100% service layer coverage** as verified by JaCoCo.

---

### Architectural and Engineering Comparison

| Architectural Dimension | Baseline Implementation (CS 320) | Enhanced Implementation (CS 499) |
|:---|:---|:---|
| **Layered Architecture** | Monolithic, tightly coupled single class | Decoupled Controller-Service-Repository multi-tier |
| **Object Mutability** | Mutable state exposed via public setters | 100% Immutable with `private final` fields |
| **Creational Pattern** | Telescoping constructor with raw checks | GoF Fluent Builder with fail-fast defensive validation |
| **Field Mutation Strategy** | Direct in-place setter invocation | Copy-builder `toBuilder()` returning new immutable instance |
| **Data Persistence Layer** | Non-thread-safe raw `java.util.HashMap` | `ContactRepository` interface + `ConcurrentHashMap` |
| **Exception Architecture** | Generic `IllegalArgumentException` | Structured hierarchy (`ValidationException`, `DuplicateContactException`, etc.) |
| **Testing Framework & Tools**| Legacy JUnit 4 without test doubles | JUnit 5 Jupiter, Mockito 5, AssertJ, and JaCoCo |
| **Automated Test Scope** | 14 basic tests (~75% statement coverage) | 77 comprehensive tests (**93% instruction coverage**, **100% service**) |

---

## 3. Alignment with Course Outcomes and Outcome-Coverage Updates
Through these comprehensive software design and engineering enhancements, I successfully met and demonstrated the course outcomes planned during Module One (Abuimeish, 2026; SNHU, n.d.):

* **Course Outcome 1 (*Employ strategies for building collaborative environments that enable diverse audiences to support organizational decision making in the field of computer science*):**  
  I fulfilled this outcome by establishing standard enterprise code organization conforming to Maven project conventions, authoring comprehensive Javadoc documentation across all interfaces, classes, and methods—documenting preconditions, postconditions, and architectural design rationale—and delivering clear, atomic Git commit messages across the project repository (`github.com/BoomBloom/CS320-final-project`). By providing clean API contracts and architectural diagrams in the project documentation, I ensured that future cross-functional engineering teams, QA automation engineers, and technical leadership can seamlessly audit, maintain, and extend the system without ambiguity.

* **Course Outcome 4 (*Demonstrate an ability to use well-founded and innovative techniques, skills, and tools in computing practices for the purpose of implementing computer solutions that deliver value and accomplish industry-specific goals*):**  
  By replacing procedural collections with an enterprise-grade Controller-Service-Repository multi-tier architecture, incorporating Gang of Four creational patterns (Builder), implementing thread-safe non-blocking concurrency mechanisms, and adopting modern testing frameworks (JUnit 5, Mockito, AssertJ, and JaCoCo), I demonstrated practical mastery of professional Java software engineering standards. These architectural patterns deliver commercial value by eliminating technical debt, preventing production data corruption, and enabling horizontal scaling in distributed environments.

* **Course Outcome 5 (*Develop a security mindset that anticipates adversarial exploits in software architecture and designs to expose potential vulnerabilities, mitigate design flaws, and ensure privacy and enhanced security of data and resources*):**  
  I embodied a proactive security posture by engineering defensive fail-fast input validation routines that protect the system against malformed or malicious data injection. Enforcing strict object immutability and eliminating public setters eliminates concurrent state-tampering vulnerabilities and time-of-check to time-of-use (TOCTOU) race condition exploits. Furthermore, the centralized exception handling and DTO abstraction prevent internal memory addresses and implementation details from leaking to external callers, while phone masking in `toString()` safeguards sensitive user contact information from unintentional log exposure.

### Outcome-Coverage Plan Evaluation & Updates
In evaluating my progress against the capstone roadmap established in Module One, I have fully satisfied all planned milestones for Category One (Software Design and Engineering). No modifications or structural changes to my outcome-coverage plan are required. My progress remains precisely aligned with the capstone schedule as I prepare for Module Three and Module Four, where I will demonstrate Course Outcome 3 (algorithmic principles and complexity trade-offs) through the optimization of an unbalanced Binary Search Tree into a memory-safe C++20 AVL Tree.

---

## 4. Reflection on the Engineering Process and Technical Challenges
The process of modifying, refactoring, and elevating this artifact was an invaluable, iterative learning experience that significantly bridged the gap between academic programming and professional software craft (Abuimeish, 2026; SNHU, n.d.). Prior to this enhancement, my understanding of creational design patterns was largely theoretical; actively implementing the Builder pattern within an existing codebase deepened my appreciation for object immutability, thread safety, and defensive API design. I learned that enforcing invariant validation boundaries at the exact moment of construction drastically simplifies downstream business logic. Because the Builder guarantees that no invalid `Contact` instance can ever be instantiated, the service layer and repository can operate with complete confidence that all in-flight entities are structurally sound and tamper-proof.

The primary technical challenge I faced during refactoring was reconciling object immutability with the business requirement to update contact fields (such as phone numbers and addresses) without re-exposing mutable setters or violating identity invariance. In traditional procedural code, developers simply invoke setters, which introduces concurrency race conditions and unpredictable side effects. To resolve this, I engineered the `toBuilder()` mutation workflow. This method extracts the current entity state into a pre-populated builder, permits field-specific modifications subject to validation, and produces a new immutable `Contact` instance while strictly enforcing the immutability of the original `contactId`.

A second technical challenge involved decoupling the service layer during automated unit testing. In the original CS 320 project, tests ran directly against live in-memory HashMap instances, creating brittle test couplings where service tests could fail due to persistence side effects. I resolved this by integrating Mockito 5 into the JUnit 5 test lifecycle, utilizing `@Mock` repositories and `ArgumentCaptor<Contact>` to inspect internal state transitions. This allowed me to verify service business behaviors, duplicate exception propagation, and method delegation in complete isolation from storage mechanics.

A third challenge centered on ensuring thread safety under concurrent workloads. Standard collections such as `HashMap` can throw `ConcurrentModificationException` or experience internal node corruption when accessed by simultaneous threads. By implementing `ConcurrentMapContactRepository` using `ConcurrentHashMap` and constructing a multi-threaded stress test with `CountDownLatch`, I verified that the system maintains data integrity under heavy concurrent write loads. Overcoming these technical hurdles has given me immense confidence in diagnosing architectural deficiencies, refactoring legacy codebases, and articulating software design trade-offs to technical and managerial stakeholders.

---

## 5. References
* Abuimeish, M. (2026). *CS 499 Module One assignment: ePortfolio enhancement plan*. Southern New Hampshire University. https://boombloom.github.io/cs499-eportfolio/
* Bloch, J. (2018). *Effective Java* (3rd ed.). Addison-Wesley Professional.
* Gamma, E., Helm, R., Johnson, R., & Vlissides, J. (1994). *Design patterns: Elements of reusable object-oriented software*. Addison-Wesley.
* Southern New Hampshire University. (n.d.). *CS 499 Milestone Two guidelines and rubric: Enhancement one: Software design/engineering* [Course document]. Brightspace.
