from __future__ import annotations

import os

from fastmcp import FastMCP

from dutch_gov_mcp.clients.ckan import CKANClient
from dutch_gov_mcp.clients.cbs import CBSClient
from dutch_gov_mcp.clients.kvk import KVKClient
from dutch_gov_mcp.tools.datasets import register_tools as register_dataset_tools
from dutch_gov_mcp.tools.cbs import register_tools as register_cbs_tools
from dutch_gov_mcp.tools.kvk import register_tools as register_kvk_tools

mcp = FastMCP("dutch-gov-mcp")
_ckan = CKANClient()
_cbs = CBSClient()
_kvk = KVKClient(api_key=os.environ.get("KVK_API_KEY"))
register_dataset_tools(mcp, _ckan)
register_cbs_tools(mcp, _cbs)
register_kvk_tools(mcp, _kvk)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
