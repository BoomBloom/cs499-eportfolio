# Professional Self-Assessment
**Course:** CS 499 Computer Science Capstone  
**Institution:** Southern New Hampshire University  
**Student:** Mohannad Abuimeish  
**Degree:** Bachelor of Science in Computer Science  
**Specialization:** Enterprise Software Engineering, Backend Systems Architecture & Full-Stack API Integration  
**Date:** December 4, 2026  

---

## 1. Introduction: Academic Journey, Strengths, and Career Trajectory
Completing the Bachelor of Science in Computer Science at Southern New Hampshire University (SNHU) and assembling this capstone ePortfolio marks the transition from writing code that merely satisfies functional prompts to engineering resilient, measurable, production-grade software systems. When I began the program roughly three years ago, my view of software development was largely syntax-driven: if an application compiled, ran without exceptions, and produced expected outputs on happy-path inputs, it felt complete. Progressing through SNHU's core software engineering, systems design, security, and full-stack curriculum—and culminating in the iterative enhancements of CS 499—fundamentally reshaped that perspective. Today, I evaluate every computing solution against non-functional rigor: architectural decoupling, deterministic asymptotic bounds, thread safety, automated regression verification, and proactive defense-in-depth security.

This maturation crystallized my career specialization as an **Enterprise Software Engineer** focused on **backend systems architecture, microservices, and full-stack API integration**. Across the projects in this portfolio and throughout my degree, my strongest technical differentiators lie in diagnosing structural bottlenecks in legacy codebases, refactoring tightly coupled logic into clean modular layers, and backing design choices with empirical benchmarks and automated test suites. Rather than viewing coding as an isolated activity, I approach engineering as a disciplined lifecycle connecting stakeholder requirements, algorithmic trade-offs, secure persistence, and clear technical communication. To build on this foundation after graduation, I plan to earn the **AWS Certified Solutions Architect – Associate** (or **Google Cloud Associate Cloud Engineer**) certification and **CompTIA Security+**, followed by pursuing a Master of Science in Computer Science or Software Engineering after two to three years of industry practice.

---

## 2. Core Competencies Across the Computer Science Program

### Collaborating in a Team Environment
Effective software engineering depends on shared conventions, transparent review workflows, and iterative teamwork rather than solitary heroics. Outside of the artifacts featured in this portfolio, **[CS 250 (*Software Development Lifecycle*)](https://github.com/BoomBloom/CS250)** grounded me in Agile and Scrum collaboration through the *SNHU Travel* project. Working with user stories taught me to decompose high-level product goals into testable increments with explicit acceptance criteria, estimate backlog items during sprint planning, and adapt cleanly when product priorities shifted mid-sprint. Those habits carried directly into my capstone workflow: across every artifact repository, I enforced standard project layouts (Maven, GNU `Makefile`, and FastAPI/PyTest structures), atomic Git commit histories, Javadoc/OpenAPI contracts, and reproducible environment templates (`.env.example`, deterministic seeders) so teammates, QA engineers, and reviewers can clone, build, and verify any service within minutes. Additionally, recording and structuring the **[Milestone One Informal Code Review](https://youtu.be/QhhhAIi65uo)** strengthened my ability to conduct constructive peer walkthroughs that surface architectural debt early and align engineering and management teams around shared remediation plans.

### Communicating with Stakeholders
Technical rigor loses organizational value if engineers cannot translate architectural decisions into business impact for diverse audiences. In **[CS 255 (*System Analysis and Design*)](https://github.com/BoomBloom/CS255)**, the *DriverPass* driving-education project challenged me to analyze raw client interview transcripts and synthesize stakeholder needs—covering practice exams, lesson scheduling, package purchases, and role-specific workflows for students, instructors, and administrators—into structured functional requirements, non-functional constraints, and UML class and behavioral diagrams. That experience directly informs how I present technical work in this ePortfolio. Rather than leaving codebases as raw repositories, I paired each enhancement with structured architectural diagrams, before-and-after comparison tables, and empirical telemetry—translating low-level mechanics such as JaCoCo coverage (93% instruction / 100% service layer), `std::chrono` latency microbenchmarks (1,277.53× search speedup), and MongoDB `.explain("executionStats")` scan reductions (99.33% fewer documents examined) into clear, decision-ready evidence for both engineering peers and non-technical stakeholders.

### Data Structures and Algorithms
Selecting the right data structure and managing its time-space trade-offs determines whether a system scales gracefully or collapses under production load. Outside of my capstone algorithms artifact, **[CS 370 (*Current and Emerging Trends in Computer Science*)](https://github.com/BoomBloom/CS-370-Project-Two-Pirate-Intelligent-Agent)** deepened my algorithmic problem-solving through the *Pirate Intelligent Agent* project, in which I trained a Deep Q-Learning agent using experience replay and reward-penalty shaping to autonomously navigate an 8×8 maze without hard-coded pathfinding rules, while **[CS 330 (*Computational Graphics and Visualization*)](https://github.com/BoomBloom/snhu-cs330-portfolio)** reinforced matrix mathematics and spatial pipeline optimization in C++.

Within this ePortfolio, **[CS 300 (*ABCU Advising Assistance Program*)](https://github.com/BoomBloom/CS300-ABCU-Advising-Program)** serves as the quantitative centerpiece of my algorithmic mastery. Auditing the original C++ implementation exposed a naive, unbalanced Binary Search Tree (BST) whose worst-case height degenerated to *O*(*n*) on sorted course catalogs, alongside passive string-based prerequisite lists and raw-pointer memory management. Refactoring the system into a self-balancing **AVL Tree** (`LL`, `RR`, `LR`, and `RL` rotations) with `std::unique_ptr` RAII move semantics and adding a **Directed Acyclic Graph (`CourseGraph`)** supporting 3-color DFS cycle detection and Kahn's topological sort transformed both safety and scalability. Accepting a modest 4-byte height field per `AVLNode` (~400 KB across 50,000 nodes) and minor rotational bookkeeping eliminated linear degeneration: at *N* = 50,000 sorted records, tree height dropped from **50,000 to 16**, sorted insertion accelerated **285×** (2.54 s to 8.9 ms), and 5,000 random searches accelerated **1,277.53×** (1,229,040.4 µs to 962.0 µs), backed by a 10/10 passing C++20 unit test suite.

### Software Engineering and Databases
Modern backend engineering sits at the intersection of maintainable application architecture and high-integrity, index-backed persistence. Outside the three capstone artifacts, two full-stack and mobile projects broadened my engineering range: in **[CS 465 (*Full Stack Development I*)](https://github.com/BoomBloom/CS-465)**, I built the *Travlr Getaways* application on the **MEAN stack** (MongoDB, Express, Angular, Node.js with Handlebars templating), connecting a customer-facing travel portal with an administrative single-page application (SPA) over RESTful endpoints; and in **[CS 360 (*Mobile Architecture and Programming*)](https://github.com/BoomBloom/snhu-cs360-portfolio)**, I engineered *SmartInventory*, a native Java Android application featuring a user authentication portal, full CRUD persistence backed by SQLite, and automated SMS low-stock alerts.

My capstone enhancements in **[CS 320](https://github.com/BoomBloom/CS320-final-project)** and **[CS 340](https://github.com/BoomBloom/CS340-Grazioso-Salvare-Dashboard)** push these principles to enterprise production standards:
* **Software Design & Engineering (CS 320 — *Grand Strand Systems*):** I replaced a monolithic, mutable `HashMap`-based service with a decoupled **Controller–Service–Repository** architecture in Java 17. Domain entities became immutable (`private final`) and validated fail-fast via the Gang of Four **Builder** pattern with a `toBuilder()` copy-mutation workflow, persistence moved behind a `ContactRepository` contract backed by `ConcurrentHashMap`, and legacy JUnit 4 tests were upgraded to **77 JUnit 5, Mockito 5, and AssertJ tests** (including 30-thread concurrency stress verification) achieving **93% instruction coverage** and **100% service-layer coverage**.
* **Databases (CS 340 — *Grazioso Salvare Animal Rescue Service*):** I elevated a 67-line PyMongo wrapper and single-notebook Dash client into a layered **FastAPI** and **Plotly Dash** service backed by strict MongoDB **`$jsonSchema`** enforcement (`validationLevel="strict"`), Pydantic v2 DTOs, a four-field **Equality-Sort-Range (ESR)** compound B-tree index (`idx_rescue_esr`), and server-side **`$match`/`$group`/`$facet` aggregation pipelines**. Replacing unanchored `$regex` scans with index-aligned `$in` breed sets cut examined documents by **97.86%–99.33%** (`COLLSCAN` to `IXSCAN`), and shifting analytics into MongoDB delivered a **15.52× speedup** over client-side Pandas grouping across **27/27 passing PyTest integration tests**.

### Security Mindset
Anticipating adversarial abuse requires embedding security controls across transport, application logic, memory ownership, and storage rather than bolting them on afterward. Outside this portfolio, **[CS 305 (*Software Security*)](https://github.com/BoomBloom/CS-305-Software-Security)** (*Artemis Financial Security Modernization*) trained me to perform structured vulnerability assessments and remediate REST API weaknesses using **SHA-256 cryptographic hashing** and **HTTPS/TLS transport hardening** in a Spring Boot service. I carried that same security-first discipline across every layer of my capstone artifacts:
* **CS 320:** Eliminated time-of-check to time-of-use (TOCTOU) race conditions via object immutability, enforced strict regex and boundary validation at object construction, prevented internal stack leakage through DTO envelopes and custom domain exceptions, and masked sensitive phone numbers in `toString()` logs.
* **CS 300:** Neutralized **Algorithmic Complexity Denial-of-Service** vectors by guaranteeing *O*(log *n*) AVL height bounds on adversarial sorted inputs, eliminated dangling pointers, double-frees, and use-after-free risks via `std::unique_ptr` RAII single-ownership semantics, and prevented infinite recursion crashes through 3-color DFS prerequisite cycle detection.
* **CS 340:** Eradicated plaintext database credentials via `.env` environment isolation and `urllib.parse.quote_plus` URI escaping, enforced salted **`bcrypt`** password hashing and signed **`HS256` JWT** authentication with least-privilege **RBAC** (`admin`, `trainer`, `viewer`), neutralized NoSQL operator injection (`$where`, `$ne`, dotted paths) via allowlisted query sanitization, and replaced unrestricted `delete_many` calls with targeted single-record deletion.

---

## 3. Synthesis of the ePortfolio Artifacts
The components that follow this self-assessment form a cohesive full-stack systems engineering narrative aligned with all five CS 499 course outcomes:

1. **Milestone One — Informal Code Review Walkthrough:** Establishes the architectural baseline by critically auditing the original CS 320, CS 300, and CS 340 codebases, diagnosing structural coupling, complexity bottlenecks, and security vulnerabilities before refactoring (**Outcomes 1, 2, 5**).
2. **Enhancement One — Software Design & Engineering (CS 320, Java 17):** Demonstrates enterprise object-oriented architecture, GoF creational patterns, thread-safe concurrency, and high-coverage automated testing at the application service tier (**Outcomes 1, 4, 5**).
3. **Enhancement Two — Algorithms & Data Structures (CS 300, C++20):** Demonstrates deterministic logarithmic performance, RAII memory safety, graph-based dependency validation, and empirical complexity trade-off analysis (**Outcomes 3, 4, 5**).
4. **Enhancement Three — Databases (CS 340, Python / FastAPI / MongoDB):** Demonstrates zero-trust credential management, RBAC authorization, schema enforcement, compound ESR B-tree indexing, and server-side aggregation pipelines (**Outcomes 1, 2, 3, 4, 5**).

Together, these artifacts validate my readiness to design, secure, optimize, document, and deliver production software systems in an enterprise engineering role.

---

## 4. Linked Coursework & Capstone Repositories
All referenced outside coursework and capstone artifact repositories are publicly accessible on GitHub:

| Course / Deliverable | Competency Area | Repository / Media Link |
|:---|:---|:---|
| **CS 499 ePortfolio** | Capstone Portal & Narratives | https://github.com/BoomBloom/cs499-eportfolio |
| **CS 499 Code Review** | Informal Walkthrough Video | https://youtu.be/QhhhAIi65uo |
| **CS 320 (Capstone Artifact 1)** | Software Design & Engineering | https://github.com/BoomBloom/CS320-final-project |
| **CS 300 (Capstone Artifact 2)** | Algorithms & Data Structures | https://github.com/BoomBloom/CS300-ABCU-Advising-Program |
| **CS 340 (Capstone Artifact 3)** | Databases & Security | https://github.com/BoomBloom/CS340-Grazioso-Salvare-Dashboard |
| **CS 250 (Outside Course)** | Agile & Team Collaboration | https://github.com/BoomBloom/CS250 |
| **CS 255 (Outside Course)** | Stakeholder & UML Analysis | https://github.com/BoomBloom/CS255 |
| **CS 305 (Outside Course)** | Software Security & TLS/SHA-256 | https://github.com/BoomBloom/CS-305-Software-Security |
| **CS 330 (Outside Course)** | 3D Graphics & C++ Pipelines | https://github.com/BoomBloom/snhu-cs330-portfolio |
| **CS 360 (Outside Course)** | Mobile Architecture & SQLite | https://github.com/BoomBloom/snhu-cs360-portfolio |
| **CS 370 (Outside Course)** | Deep Q-Learning Intelligent Agent | https://github.com/BoomBloom/CS-370-Project-Two-Pirate-Intelligent-Agent |
| **CS 465 (Outside Course)** | Full-Stack MEAN Architecture | https://github.com/BoomBloom/CS-465 |

---

## 5. References
* Abuimeish, M. (2026a). *CS 499 Module One assignment: ePortfolio enhancement plan*. Southern New Hampshire University. https://boombloom.github.io/cs499-eportfolio/
* Abuimeish, M. (2026b). *CS 250: Software development lifecycle reflection* [Repository]. GitHub. https://github.com/BoomBloom/CS250
* Abuimeish, M. (2026c). *CS 255: System analysis and design (DriverPass)* [Repository]. GitHub. https://github.com/BoomBloom/CS255
* Abuimeish, M. (2026d). *CS 305: Artemis Financial software security modernization* [Repository]. GitHub. https://github.com/BoomBloom/CS-305-Software-Security
* Abuimeish, M. (2026e). *CS 330: Computational graphics and visualization portfolio* [Repository]. GitHub. https://github.com/BoomBloom/snhu-cs330-portfolio
* Abuimeish, M. (2026f). *CS 360: SmartInventory Android application portfolio* [Repository]. GitHub. https://github.com/BoomBloom/snhu-cs360-portfolio
* Abuimeish, M. (2026g). *CS 370: Pirate intelligent agent (Deep Q-Learning)* [Repository]. GitHub. https://github.com/BoomBloom/CS-370-Project-Two-Pirate-Intelligent-Agent
* Abuimeish, M. (2026h). *CS 465: Travlr Getaways MEAN full-stack application* [Repository]. GitHub. https://github.com/BoomBloom/CS-465
* Bloch, J. (2018). *Effective Java* (3rd ed.). Addison-Wesley Professional.
* Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2022). *Introduction to algorithms* (4th ed.). MIT Press.
* Gamma, E., Helm, R., Johnson, R., & Vlissides, J. (1994). *Design patterns: Elements of reusable object-oriented software*. Addison-Wesley.
* Kleppmann, M. (2017). *Designing data-intensive applications: The big ideas behind reliable, scalable, and maintainable systems*. O'Reilly Media.
* MongoDB, Inc. (2024). *MongoDB manual: Compound indexes, ESR rule, schema validation, and aggregation pipeline optimization*. https://www.mongodb.com/docs/manual/
* OWASP Foundation. (2021). *OWASP Top 10: The ten most critical web application security risks*. https://owasp.org/www-project-top-ten/
* Southern New Hampshire University. (n.d.). *CS 499 Computer Science capstone final project guidelines and rubric* [Course document]. Brightspace.
