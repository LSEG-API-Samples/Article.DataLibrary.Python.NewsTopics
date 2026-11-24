import lseg.data as ld
from lseg.data.content import news
import newscodes
from pathlib import Path
import pandas as pd

#Load the topic news codes dictionary

news_codes_json_file = 'news_codes.json'
news_codes_excel_file = '409397.xlsx'
news_codes_dict = {}
if Path(news_codes_json_file).exists():
    print(news_codes_json_file+" file exists")
    print("Load topic news codes.")
    news_codes_dict = newscodes.load(news_codes_json_file)
else:
    print(news_codes_json_file + " file does not exist")
    if Path(news_codes_excel_file).exists():
        print(news_codes_excel_file+" file exists")
        print("Load topic news codes.")
        news_codes_dict = newscodes.load_excel(news_codes_excel_file)
        print("Save topic news codes. " + news_codes_json_file)
        newscodes.save(news_codes_dict, news_codes_json_file)
    else:
        print(news_codes_excel_file+" file does not exist")
        
# Open LD session
ld.open_session()


#Define a function to retreive a news code label from a news code

def pull_news_code(news_code):
    #print(news_code)
    news_metadata="https://api.refinitiv.com/data/news/v1/metadata/"+news_code
    request_definition = ld.delivery.endpoint_request.Definition(
        url = news_metadata,
        method = ld.delivery.endpoint_request.RequestMethod.GET)
    response = request_definition.get_data()
    newsCode = response.data.raw
    #print(newsCode)
    if 'newsCode' in newsCode:
        return {newsCode['newsCode']['id']:newsCode['newsCode']['label']}
    else:
        return {}

#Define a function to create a data frame with topic labels
        
def format_news_table(concept_dict, headlines_raw):
    data_array = []

    if isinstance(headlines_raw, dict) and 'data' in headlines_raw:
        news_data = headlines_raw['data']
    elif isinstance(headlines_raw, list) and headlines_raw and 'data' in headlines_raw[0]:
        news_data = headlines_raw[0]['data']
    else:
        return pd.DataFrame(data_array)

    for story in news_data:
        topics = []
        rics = []
        perm_ids = []
        meta = ""

        news_item = story.get('newsItem', {})
        content_meta = news_item.get('contentMeta', {})
        subject = content_meta.get('subject', [])

        for code in subject:
            qcode = code.get('_qcode', '')
            if not qcode:
                continue

            if qcode.startswith('R:'):
                rics.append(qcode.split(':', 1)[1])
            elif qcode.startswith('P:'):
                perm_ids.append(qcode.split(':', 1)[1])
            elif qcode.startswith('Meta:'):
                meta = qcode.split(':', 1)[1]
            else:
                topic = concept_dict.get(qcode)
                if topic:
                    topics.append(topic)
                else:
                    temp_newscode = pull_news_code(qcode)
                    if temp_newscode:
                        concept_dict.update(temp_newscode)
                        topics.append(next(iter(temp_newscode.values())))
                    else:
                        topics.append(qcode)

        creator_list = content_meta.get('creator', [])
        creator_qcode = creator_list[0].get('_qcode', '') if creator_list else ''
        source = concept_dict.get(creator_qcode)

        if source is None:
            temp_newscode = pull_news_code(creator_qcode) if creator_qcode else {}
            if temp_newscode:
                concept_dict.update(temp_newscode)
                source = next(iter(temp_newscode.values()))
            else:
                source = creator_qcode

        item_meta = news_item.get('itemMeta', {})
        title = item_meta.get('title', [{}])[0].get('$', '')
        first_created = item_meta.get('firstCreated', {}).get('$', '')
        version_created = item_meta.get('versionCreated', {}).get('$', '')

        data_array.append(
            {
                'StoryId': story.get('storyId', ''),
                'Meta': meta,
                'Headline': title,
                'FirstCreated': first_created,
                'VersionCreated': version_created,
                'RIC': ' '.join(rics),
                'PermId': ' '.join(perm_ids),
                'Creator': source,
                'Topics': topics,
            }
        )

    return pd.DataFrame(data_array)

#Retrieve news headlines

response = news.headlines.Definition("LEN", count=100).get_data()
print(response.data.df)

#Pass the news codes dictionary ane headlines raw data to the format_news_table fucntion 
print(format_news_table(news_codes_dict, response.data.raw))

#Update the news codes dictionary JSON file and close the session
newscodes.save(news_codes_dict, news_codes_json_file)
ld.close_session()