from gllm_docproc.downloader.html.scraper.web_scraper_executor import WebScraperExecutor
from gllm_docproc.loader.html import HTMLFlatLoader
from gllm_docproc.loader import PipelineLoader
from gllm_docproc.parser.html import HTMLFlatParser
from bs4 import BeautifulSoup
from ..utils import clean_soup, extract_title, get_relevant_images


class WebScraperExecutorWrapper:
    
    def __init__(self, url,session=None):
        self.url = url
        self.session = session

    def scrape(self):
        scraper = WebScraperExecutor(
            urls=[self.url],
        )
        result = scraper.get_url_content_pairs()
        try:
            '''
            result is a list

            the first element is url (string)
            the second element is HTML Content as bytes
            '''

            content = result[0][1]

            soup = BeautifulSoup(
                content, 'lxml', from_encoding=None
            )

            cleaned_soup = clean_soup(soup)
            images = get_relevant_images(cleaned_soup,self.url)
            title = extract_title(cleaned_soup)

            content = result[0][1].decode("utf-8") if isinstance(result[0][1], bytes) else result[0][1]

            pipe = PipelineLoader()
            pipe.add_loader(HTMLFlatLoader())
            loaded_elements = pipe.load(content)

            parser = HTMLFlatParser()
            extracted_content = parser.parse(loaded_elements)

            # Convert list to string by joining elements
            if isinstance(extracted_content, list):
                parsed_content = ' '.join(str(element) for element in extracted_content)
            else:
                parsed_content = str(extracted_content)

            return parsed_content, images, title
        
        except Exception as e:
            print("Error! : " + str(e))
            return "", [], ""
