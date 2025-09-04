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
from dotenv import load_dotenv
load_dotenv()


def get_api_key() -> str:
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

def get_server_url() -> str:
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

def _clean_firecrawl_response(response: BaseModel) -> dict[str, Any]:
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

def _set_content_from_formats(result: dict[str, Any], formats: list[str]) -> dict[str, Any]:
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

def scrape(url, **kwargs: Any):
    fc_scrapper = FirecrawlApp(api_key=get_api_key(), api_url=get_server_url())
    try:
        if "formats" not in kwargs:
            kwargs["formats"] = ["html"]
        response = fc_scrapper.scrape_url(url=url, **kwargs)
        filtered_response = _clean_firecrawl_response(response)

        element_metadata = ElementMetadata(
            source=url,
            source_type=HTML,
            loaded_datetime=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        )
        filtered_response["element_metadata"] = element_metadata.model_dump()
        processed_result = _set_content_from_formats(filtered_response, kwargs["formats"])
        

        # Extract specific components
        content = processed_result.get("content", "")
        title = processed_result.get("metadata", {}).get("title", "") or processed_result.get("title", "")
        images = processed_result.get("metadata", {}).get("image", "") or processed_result.get("image", [])
        
        # Debug: Print the structure to see what's available
        print("Available keys in processed_result:", list(processed_result.keys()))
        print(f"Title: {title}, type: {type(title)}")
        print(f"Number of images: {len(images)}, type: {type(images)}")
        print(f"Content length: {len(content)}, type: {type(content)} ")
        print(f"Content: {content}")
        print(processed_result)

        # loader = PipelineLoader()
        # loader.add_loader(HTMLFlatLoader())
        # loaded_element = loader.load(content)

        # parser = HTMLFlatParser()
        # parsed_content = parser.parse(loaded_element)
        
        # print(f"Parsed content: {parsed_content[:200]}")
        # print(type(parsed_content))
        return processed_result
    except Exception as e:
        print("Error! : " + str(e))
        return "", [], ""


urls = ["https://www.hotels.com/ho551737/breve-azurine-lagoon-retreat-karimunjawa-islands-indonesia/"]

url1 = "https://www.backindo.com/karimunjawa-travel-guide/"
url2 = "https://www.hotels.com/ho551737/breve-azurine-lagoon-retreat-karimunjawa-islands-indonesia/"

scrape(url1,formats=["markdown"],)