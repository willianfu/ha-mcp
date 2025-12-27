from fastmcp import FastMCP
import logging

# 初始化 FastMCP 服务器实例
# 单独放在这里是为了避免循环导入，并让 tools 模块可以引用它
mcp = FastMCP("HomeAssistant")
logger = logging.getLogger("mcp_server")
