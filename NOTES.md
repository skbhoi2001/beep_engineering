City aliases and mixed-case city names failed because normalization looked up the original case.
I fixed normalize_city by lowercasing the lookup while preserving title-cased output.
The 0-2 and 1-3 year ranges were wrong because min_years returned the last number in the range.
I changed min_years to return the first number.
Duplicate jobs failed because dedupe compared raw, case-sensitive company, title, and city values.
I changed dedupe to compare lowercase, stripped values and normalized cities.
I added the search function, pytest coverage, a mobile page, and a FastAPI GET /jobs endpoint.
I tried the pytest console script and found it missing, then used Python 3.13 with pytest installed.
I did not deploy the page or change the existing test files.
I did not add the HTTP endpoint to the existing functions; it is served from app.py.
