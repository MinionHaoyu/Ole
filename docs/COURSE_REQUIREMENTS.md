# Course submission checklist

Working checklist for [The Final Project](https://tc.instructure.com/courses/34781/assignments/217553). Check the current assignment for exact grading criteria, deadlines and submission instructions before release.

## Data and dashboard

- [ ] State the research questions and audience. Fetch data from at least one public REST API with Python requests, check HTTP status, handle errors and unpack nested JSON. Keep credentials out of Git.
- [ ] Use Pandas to standardize text and types, remove duplicates and irrelevant records, and justify missing-value handling. Derive metrics with NumPy vectorization or Pandas groupby.
- [ ] Store cleaned data in typed SQLite tables. Check persistence and use SQL to read dashboard data directly from SQLite. Trace a stored record through to a chart.
- [ ] Build at least three distinct interactive Plotly charts across the project using Plotly Express or graph_objects. Encode multiple dimensions and check titles, labeled axes, legends and informative hover details on each.
- [ ] Use Dash html and dcc components for a title, short guidance, a dedicated filter panel with at least two interactive controls and a chart grid. Check for overlap at narrow widths.
- [ ] Use @app.callback to filter or query records and update charts as controls change. Include at least one callback with multiple inputs or outputs. A design prototype alone does not verify this step.
- [ ] Demonstrate an empty selection and recovery. Confirm that an empty result clears previous values.

## Submission evidence

- [ ] Maintain a public GitHub repository with modular work and incremental commits from both contributors.
- [ ] Prepare a Python notebook (.ipynb) that reproduces the analysis. Run it from a clean kernel.
- [ ] At release, write README.md with title, overview, questions, API sources, architecture, setup, run instructions and dashboard screenshots or GIF.
- [ ] Prepare a high-resolution digital poster (.pdf) with title, authors, Colab QR code, motivation, audience, pipeline diagram, cleaning challenges, Plotly figures, two or three findings, dashboard screenshots, GitHub URL and GitHub QR code.
- [ ] Confirm team size with the instructor before assigning presentation roles. The assignment describes three presenters and the project plan lists two contributors. Rehearse the ten-minute presentation with two topics or slides per presenter.
- [ ] Submit the notebook and PDF poster and complete the collaboration reflection linked in the assignment.
- [ ] Test the repository link while signed out and follow the setup instructions from a fresh clone. Check that the poster and notebook report the same results as the dashboard.
