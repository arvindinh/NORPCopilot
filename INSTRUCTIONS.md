# Project Instructions

This project can currently extract schemas from SQL files into a JSON structure, which can then be parsed into a graph format.

## AI Workflow

To build and run the project, there are two simple commands you will likely need to know depending on what you want to do:

### 1. Extracting the Schema
To set up the environment, install the dependencies, and extract the schema from `data/raw/netflixdb-mysql.sql` into `data/processed/schemas.json`, simply run:

```bash
./run.sh
```

**Notes on `./run.sh`:**
- You **can** safely run `./run.sh` multiple times. 
- Running it multiple times will completely **replace/overwrite** the existing `data/processed/schemas.json` file on each run (it does *not* append to the end of the file or merge the contents).

### 2. Testing the Project
To run all of the pytest unit tests and ensure the graph logic works smoothly, simply run:

```bash
./run_tests.sh
```

This will automatically handle activating the environment, installing any newly required packages from `requirements.txt`, and running all test cases.
