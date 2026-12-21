# CS 340: Grazioso Salvare Rescue Dog Dashboard

This repository holds my final project from CS 340 (Client/Server Development) at SNHU. It is a Dash web application that helps Grazioso Salvare, a search-and-rescue training company, find shelter dogs to train. It reads 10,000 Austin Animal Center records from MongoDB through a reusable CRUD module that I wrote in Project One.

## Files

| File | What it is |
|---|---|
| `ProjectTwoDashboard.ipynb` | The final dashboard (Project Two): rescue-type filters, an interactive data table, a breed pie chart and a map of the selected dog |
| `CRUD_Python_Module.py` | The `AnimalShelter` class from Project One, which handles all of the dashboard's database access |
| `OmarRaymondCS340Project2.docx` | The Project Two README: required functionality, screenshots, tools, setup steps and challenges |

## Running the dashboard

1. Load `aac_shelter_outcomes.csv` into MongoDB as `aac.animals`, and create an `aacuser` account with readWrite access to `aac`. The full commands are in the Project Two README.
2. Install the libraries: `pip install pymongo pandas dash jupyter-dash dash-leaflet plotly jupyterlab`.
3. Put the notebook and `CRUD_Python_Module.py` in the same folder, and set the password line in the notebook.
4. Run all cells. The notebook reaches the database only through the CRUD module:

```python
from CRUD_Python_Module import AnimalShelter

shelter = AnimalShelter("aacuser", password)
water_rescue_dogs = shelter.read(build_query("water"))
```

The last line, `app.run_server(mode='external')`, starts the dashboard and prints its link.

## Reflection

### How do you write programs that are maintainable, readable, and adaptable?

I try to give each part of a program one job, name things for what they do, and keep anything that might change in one place. The CRUD module from Project One is the clearest example. All of the MongoDB code lives in one `AnimalShelter` class. The username and password are passed in when the object is created instead of being written into the module, and the host, port, database and collection have defaults that can be changed with arguments. Every method checks its input, catches database errors itself, and returns a simple value: True or False, a list, or a count. Each one has a docstring that says what it takes and what it returns.

That paid off in Project Two. The dashboard never uses PyMongo directly; each filter is a single call to `shelter.read(query)`. Because I had already tested the module with assert statements in Project One, I could trust the data layer and spend my time on the interface. A failed query returns an empty list, so the dashboard shows an empty table instead of crashing. I used the same idea inside the dashboard. The rescue-type table from the client's specification is stored once, in `RESCUE_TYPES`, and the radio buttons, the queries and the summary line are all built from it, so changing a breed or an age range is a one-line edit. I also read the map's columns by name instead of by position, so the code keeps working if the column order changes.

In the future, I could use the module anywhere Python needs this data: a Flask API, a scheduled report, a command-line tool for shelter staff, or another shelter's collection, by passing a different `database_name` or `collection_name`. Its create, update and delete methods, which the dashboard doesn't use yet, could support an app for recording adoptions and transfers.

### How do you approach a problem as a computer scientist?

I start by working out exactly what the client needs, then break the work into layers that I can build and test one at a time. For Grazioso Salvare, the Dashboard Specifications Document listed each rescue type with its preferred breeds, sex and age range. I turned that table directly into data and wrote one query per rescue type from it. On the database side, I imported the data with mongoimport, added an index on breed (which every rescue query filters on) and confirmed with explain() that MongoDB used it, and created an aacuser account that can only read and write the aac database. Then I built upward: the CRUD module and its tests, the data table in Module Six, and finally the filters, pie chart and map, testing in Codio after each step.

This project was different from my earlier courses because the requirements came from a client instead of a list of instructions, and the work covered every layer, from the database to the screen. Security and reuse mattered too: the code had to be safe to run against real data and easy for someone else to pick up.

For future client requests, I would use the same techniques: design the database around the questions the client needs answered, index the fields those queries use, give each application an account with only the access it needs, keep data access in a reusable, tested module, and test failure cases as well as normal ones. My instructor's feedback also showed me that documentation is part of the product, so I would write a short guide to using the application, with code examples and screenshots, from the start.

### What do computer scientists do, and why does it matter?

Computer scientists build systems that turn raw data into information people can act on, and they make those systems reliable, secure and easy to change. That matters because people make real decisions based on what the software shows them.

For Grazioso Salvare, the shelter data was 10,000 records that staff would otherwise have to search by hand or with database queries. With the dashboard, one click narrows them to the dogs that fit a rescue type (17 for water rescue, 5 for mountain or wilderness rescue, and 4 for disaster or individual tracking), shows where each dog is on a map, and charts the breed mix. Staff spend less time searching and less money training dogs that turn out to be a poor fit, so trained rescue dogs get into the field sooner. Because the rescue types live in one table and the database code lives in one module, the company can add a new rescue type or point the dashboard at new data without rebuilding it.

## Contact

Omar Raymond
