import logging
import sys
import os

# 确保可以找到本地模块
try:
    from .config import settings
    from .mcp_server import mcp
    # 导入工具以确保它们被注册到 mcp 实例中
    from . import tools
    # 导入提示以确保它们被注册到 mcp 实例中
    from . import prompts
    # 导入资源以确保它们被注册到 mcp 实例中
    from . import resources
except ImportError:
    import sys
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    from config import settings
    from mcp_server import mcp
    import tools
    import prompts
    import resources

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("main")

def main():
    """
    根据配置启动 MCP 服务器。
    """
    mode = settings.mcp_mode
    if isinstance(mode, str):
        modes = [mode]
    else:
        modes = mode

    # 目前 FastMCP 的 run 方法通常是阻塞的，因此一次只能运行一种模式
    # 如果用户配置了多个，我们只取第一个，或者提示不支持
    # 除非使用多进程/线程，但这里保持简单，优先支持切换
    
    current_mode = modes[0].lower()
    # print(f"DEBUG: detected mode from settings: {current_mode}") 
    logger.info(f"正在启动 MCP 服务器，模式: {current_mode}")

    try:
        if current_mode == "stdio":
            # Stdio 模式
            # 注意：在 Stdio 模式下，不要向 stdout 打印任何非 JSON-RPC 消息
            logger.info("进入 Stdio 模式，等待客户端连接...")
            mcp.run()
        
        elif current_mode == "http":
            cfg = settings.http_settings
            host = cfg.get("host", "0.0.0.0")
            port = cfg.get("port", 8000)
            logger.info(f"HTTP 模式监听: http://{host}:{port}")
            # 注意：FastMCP 的 "sse" transport 其实就是标准的 MCP over HTTP (SSE)
            # 如果你要区分 "streamableHttp" (可能指标准的 SSE) 和 "sse"，在 FastMCP 中它们通常是一回事
            # 但为了满足配置区分，我们在这里统一使用 transport="sse"，但使用 http 配置块的参数
            mcp.run(transport="http", host=host, port=port)
        
        elif current_mode == "sse":
            cfg = settings.sse_settings
            host = cfg.get("host", "0.0.0.0")
            port = cfg.get("port", 8001)
            logger.info(f"SSE 模式监听: http://{host}:{port}/sse")
            mcp.run(transport="sse", host=host, port=port)
        
        else:
            logger.error(f"未知的 MCP 模式: {current_mode}。支持的模式: stdio, http, sse")
            sys.exit(1)
            
    except Exception as e:
        logger.error(f"服务器运行出错: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
