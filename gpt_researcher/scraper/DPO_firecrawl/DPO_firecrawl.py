from firecrawl import FirecrawlApp
from gllm_docproc.model.element_metadata import HTML, ElementMetadata
from gllm_docproc.loader.html import HTMLFlatLoader
from gllm_docproc.loader import PipelineLoader
from gllm_docproc.parser.html import HTMLFlatParser
from pydantic import BaseModel
from typing import Any
import os
import json
from datetime import datetime

class DPOFireCrawlWrapper:
    def __init__(self, link, session=None):
        self.link = link
        self.session = session
        self.firecrawl = FirecrawlApp(api_key=self.get_api_key(), api_url=self.get_server_url())

    def get_api_key(self) -> str:
        """
        Gets the FireCrawl API key
        Returns:
        Api key (str)
        """
        try:
            api_key = os.environ["FIRECRAWL_API_KEY"]
        except KeyError:
            raise Exception(
                "FireCrawl API key not found. Please set the FIRECRAWL_API_KEY environment variable.")
        return api_key
    
    def get_server_url(self) -> str:
        """
        Gets the FireCrawl server URL.
        Default to official FireCrawl server ('https://api.firecrawl.dev').
        Returns:
        server url (str)
        """
        try:
            server_url = os.environ["FIRECRAWL_SERVER_URL"]
        except KeyError:
            server_url = 'https://api.firecrawl.dev'
        return server_url
    
    def scrape(self, **kwargs: Any):
        
        try:
            if "formats" not in kwargs:
                kwargs["formats"] = ["html"]
            response = self.firecrawl.scrape_url(url=self.link, **kwargs)
            filtered_response = self._clean_firecrawl_response(response)

            element_metadata = ElementMetadata(
                source=self.link,
                source_type=HTML,
                loaded_datetime=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            )
            filtered_response["element_metadata"] = element_metadata.model_dump()
            processed_result = self._set_content_from_formats(filtered_response, kwargs["formats"])

            content = processed_result.get("content", "")
            title = processed_result.get("metadata", {}).get("title", "") or processed_result.get("title", "")
            images = processed_result.get("metadata", {}).get("image", "") or processed_result.get("image", [])

            loader = PipelineLoader()
            loader.add_loader(HTMLFlatLoader())
            loaded_content = loader.load(content)

            parser = HTMLFlatParser()
            parsed_content = parser.parse(loaded_content)

            # Convert the list into string
            if isinstance(parsed_content, list):
                parsed_text = ' '.join(str(element) for element in parsed_content)
            else:
                parsed_text = str(parsed_content)
            
            return parsed_text, images, title
            
        except Exception as e:
            print("Error! : " + str(e))
            return "", [], ""

    def _clean_firecrawl_response(self, response: BaseModel) -> dict[str, Any]:
        """Serialize Firecrawl response to a JSON-serializable dictionary.

        Args:
            response: The Firecrawl response object.

        Returns:
            dict[str, Any]: A JSON-serializable dictionary.
        """
        raw_dict = response.model_dump(exclude_none=True)

        # by default json saved as function, which cannot be serialized
        # Remove non-serializable fields
        serializable_dict = {}
        for key, value in raw_dict.items():
            try:
                json.dumps(value)
                serializable_dict[key] = value
            except (TypeError, ValueError):
                continue

        return serializable_dict
    
    def _set_content_from_formats(self, result: dict[str, Any], formats: list[str]) -> dict[str, Any]:
        """Set content field based on available formats.

        Args:
            result (dict[str, Any]): The result dictionary to process.
            formats (list[str]): The list of formats to check.

        Returns:
            dict[str, Any]: A new dictionary with content field set based on available formats.
        """
        # Create a copy to avoid side effects
        updated_result = result.copy()

        # To return same format as HTMLDownloader
        if "html" in formats and "html" in updated_result:
            updated_result["content"] = updated_result.pop("html")

        elif "rawHtml" in formats and "rawHtml" in updated_result:
            updated_result["content"] = updated_result.pop("rawHtml")

        return updated_result