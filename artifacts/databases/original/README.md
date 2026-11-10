# CS 340 Project Two: Grazioso Salvare Dashboard

**Author:** Mohannad Abuimeish

Interactive MongoDB/Dash dashboard built for Grazioso Salvare. It filters Austin Animal Center outcomes data by rescue-dog profile  Water Rescue, Mountain/Wilderness Rescue, and Disaster/Individual Tracking — and displays matching animals in a data table, a breed distribution pie chart, and a geolocation map. The dashboard connects to MongoDB through the `AnimalShelter` CRUD module built in Project One.

## Contents

- `ProjectTwoDashboard.ipynb`  the Dash dashboard notebook (Project Two)
- `CRUD_Python_Module.py`  the MongoDB CRUD module (Project One), used by the dashboard to read data

## Module Eight Journal  Portfolio Reflection

### Writing Maintainable, Readable, and Adaptable Programs

I write maintainable code by keeping each piece of the program focused on a single job and by separating concerns instead of mixing everything together. The clearest example of this in Project Two is the `CRUD_Python_Module.py` file I built in Project One. That module only knows how to talk to MongoDB: connect, create, read, update, and delete. It doesn't know anything about Dash, filters, or charts. When I built the dashboard, I just imported the `AnimalShelter` class and called `db.read(query)` whenever I needed data, without rewriting any database logic inside the dashboard code.

This separation paid off in a few concrete ways. First, readability: anyone opening the dashboard notebook can see that data comes from `db.read()` without needing to understand pymongo syntax. Second, maintainability: if the database connection details ever change (a new host, a new authentication method), I only have to update one file instead of hunting through dashboard callbacks. Third, adaptability: because the CRUD module takes a generic query dictionary rather than hardcoded logic, I could reuse the exact same class for a completely different collection or a different client's dataset just by changing the queries I pass in, not the module itself.

Beyond this course, I could reuse this same CRUD module as the data-access layer for any other MongoDB-backed project — a REST API, a different dashboard, or even a command-line tool — since it doesn't depend on Dash or any specific front end. That's really the advantage of building this kind of module in the first place: it becomes a reusable building block instead of a one-off script.

### Approaching a Problem as a Computer Scientist

For this project, I started by translating Grazioso Salvare's plain-language requirements into concrete technical specifications before writing any code. The client wanted the dashboard to help identify dogs suited for water rescue, mountain/wilderness rescue, and disaster/individual tracking. I broke that down into specific MongoDB queries filtering on `animal_type`, `breed`, `sex_upon_outcome`, and age range for each rescue category, then mapped those queries to interactive filter options, a data table, a breed pie chart, and a geolocation map showing where matching animals are located.

This differed from earlier assignments in other courses, where requirements were usually already spelled out as a specific function to implement. Here, I had to interpret a client's real-world need (matching rescue dogs to rescue types) and design the data model and queries myself, then verify the results actually made sense for the use case rather than just checking that code ran without errors. It required more back-and-forth between the specification document, the schema of the existing Austin Animal Center data, and the dashboard behavior I was building on top of it.

For future client database work, I'd keep using this same approach: start from the client's actual goals, identify what questions the database needs to answer, design the schema and queries around those questions, and build a reusable data-access layer before touching the UI. I'd also keep testing queries independently (as I did in the Jupyter Notebook) before wiring them into a live dashboard, since it's much easier to debug a query in isolation than inside a running application.

### What Computer Scientists Do, and Why It Matters

Computer scientists take a real-world problem, often one where the person facing it isn't thinking in terms of data structures or queries, and turn it into a working system that makes that problem easier to solve. In this project, Grazioso Salvare's problem was time and expertise: matching the right dog to the right rescue mission by manually filtering through shelter records. My work turns that manual process into a few clicks.

That matters because it lets Grazioso Salvare's staff spend their time training rescue dogs and coordinating missions instead of digging through spreadsheets. The dashboard gives them an interactive, visual way to see candidate dogs by rescue type, along with their locations, which speeds up decision-making and reduces the chance of overlooking a good candidate buried in a large dataset. More broadly, this is what computer science contributes to any organization: taking domain expertise, encoding it into logic and queries, and building tools that let non-technical staff work faster and more confidently with their own data.
