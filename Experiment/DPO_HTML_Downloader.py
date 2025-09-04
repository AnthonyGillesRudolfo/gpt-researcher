from gllm_docproc.downloader.html.scraper.web_scraper_executor import WebScraperExecutor
from gllm_docproc.parser.html import HTMLFlatParser
from gllm_docproc.downloader.html import HTMLDownloader
import json
from gllm_docproc.loader.html import HTMLFlatLoader
from gllm_docproc.loader import PipelineLoader
from gllm_docproc.downloader.html.utils import clean_url

from bs4 import BeautifulSoup
from gpt_researcher.scraper.utils import clean_soup, get_relevant_images, extract_title,get_text_from_soup



urls = ["https://www.backindo.com/karimunjawa-travel-guide/"]

url1 = "https://www.backindo.com/karimunjawa-travel-guide/"
url2 = "https://www.hotels.com/ho551737/breve-azurine-lagoon-retreat-karimunjawa-islands-indonesia/"

scraper = WebScraperExecutor(
            urls=urls
)
result = scraper.get_url_content_pairs()


content = result[0][1]

soup = BeautifulSoup(content, "lxml", from_encoding=None)
cleansoup = clean_soup(soup)
images = get_relevant_images(cleansoup,urls)
title = extract_title(cleansoup)
text = get_text_from_soup(cleansoup)

content = result[0][1].decode("utf-8") if isinstance(result[0][1], bytes) else result[0][1]
print(type(content))
# output_dir = 'downloader_htmldownloader/output/download'
# down = HTMLDownloader()
# down.download(url2,output_dir)

# downloaded_html_json_path = output_dir + "/" + clean_url(url2) + ".json"
# with open(downloaded_html_json_path, "r") as f:
#     downloaded_html_json = json.load(f)
#     loader_source = downloaded_html_json.get("content")


pipe = PipelineLoader()
pipe.add_loader(HTMLFlatLoader())
loaded_elements = pipe.load(content)
# print("Successfully loaded HTML with total %d elements", len(loaded_elements))
# print(type(loaded_elements))

parser = HTMLFlatParser()
res = parser.parse(loaded_elements)
print(type(res))

# Convert list to string by joining elements
if isinstance(res, list):
    parsed_text = ' '.join(str(element) for element in res)
else:
    parsed_text = str(res)
print(parsed_text[:500])
print(type(text))
print(type(parsed_text))
# print(images)
# print(title)

# filename = "htmldownloaderResult_url2"
# output_md_path = f"Experiment/DPO_Firecrawl_vs_HTML_Scraping_Result/{filename}.md"
# with open (output_md_path,"a") as f:
#     f.write(f"Scraped and Parsed from: {url2}")
#     f.write("\n## Result\n")
#     f.write(str(res))
#     f.write('\n')






