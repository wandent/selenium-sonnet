Create a crawler application using the python library selenium
Requirements

- the crawler is supposed to run over a command line.
- the crawler should respect the robots.txt file
-  It should receive as paramters the url of the site
-  the maximum number of pages and the delay to run the crawling.
-  The content captured should be stored on the folder output/site-url where site-url is the root url. 
- Also, for all the data you read you should remove the html tags and other content and keep only the text. You should persist the files in txt format.
- It should respect the original html file names and the hierarchy of the original site when outputting the files.
- The crawler should remove any previous file from the output/site-url folder before a new craw for the site requested.
- It should generate a report.json file with the results of the crawling process such as:
    - the site url requested
    - max pages
    - delay
    - robots.txt parameters detected
    - time to run the crawling
    - number of pages captured
    - output folder created for the site
    - summary of errros found during the process.


You should create a python virtual environment to install and import the libraries. 
You should run tests to make sure the crawling process is working successfully.

Create a readme.md with all the relevant information. 