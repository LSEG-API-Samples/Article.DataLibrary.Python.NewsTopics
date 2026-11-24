# Working with News Topic Codes in the LSEG Data Library for Python

When retrieving news through the LSEG Data Library, using keywords alone can sometimes return results that are too broad. For example, a query for fixed income may return articles that mention fixed income markets but are not specifically related to government bond yields. A better approach is to use News Topic Codes, which provide a standardized way to classify and filter news content. According to guidance from the LSEG Developer Community, topic codes are the recommended mechanism for retrieving more targeted news results. 

This article explains how to discover, retrieve, and use News Topic Codes with LSEG Workspace and the LSEG Data Library for Python. It covers obtaining topic metadata from Workspace, Excel files, and the News Metadata API, using topic filters in news queries, converting QCodes into human-readable labels, and building a topic-enriched news analysis workflow.

For the full article, please refer to the [Working with News Topic Codes in the LSEG Data Library for Python](https://developers.lseg.com/en/article-catalog/article/working-with-news-topic-codes-in-the-lseg-data-library-for-pytho) article on the [LSEG Developer Community](https://developers.lseg.com/en) website.

## Sample Code
1. **newscode.py**: The **newscodes** Python module for loading and managing news topic codes.
2. **news_topics_labels.ipynb++**: A sample Jupyter Notebook.
3. **news_topics_lables.py**: A sample Python script for use in the Python console.
