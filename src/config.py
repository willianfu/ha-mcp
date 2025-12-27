import yaml
import os
from typing import Dict, Any, Union, List

class Config:
    def __init__(self, config_path: str = "config.yaml"):
        self.config_path = config_path
        self._config: Dict[str, Any] = {}
        self.load()

    def load(self):
        """从 YAML 文件加载配置。"""
        if not os.path.exists(self.config_path):
            raise FileNotFoundError(f"未在 {self.config_path} 找到配置文件")
        
        with open(self.config_path, 'r', encoding='utf-8') as f:
            self._config = yaml.safe_load(f)

    @property
    def ws_url(self) -> str:
        return self._config.get("homeassistant", {}).get("ws_url", "")

    @property
    def token(self) -> str:
        return self._config.get("homeassistant", {}).get("token", "")

    @property
    def reconnect_interval(self) -> int:
        return self._config.get("homeassistant", {}).get("reconnect_interval", 5)

    @property
    def timeout(self) -> int:
        return self._config.get("homeassistant", {}).get("timeout", 10)

    @property
    def mcp_mode(self) -> Union[str, List[str]]:
        """获取 MCP 运行模式"""
        return self._config.get("mcp", {}).get("mode", "stdio")

    @property
    def http_settings(self) -> Dict[str, Any]:
        """获取 HTTP 模式配置"""
        return self._config.get("mcp", {}).get("http", {"host": "0.0.0.0", "port": 8000})

    @property
    def sse_settings(self) -> Dict[str, Any]:
        """获取 SSE 模式配置"""
        return self._config.get("mcp", {}).get("sse", {"host": "0.0.0.0", "port": 8001})

    @property
    def domains_config(self) -> Dict[str, Any]:
        """获取配置中定义的 Domain 信息"""
        return self._config.get("domains", {})

# 全局实例
base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
config_file = os.path.join(base_path, "config.yaml")
if not os.path.exists(config_file):
    config_file = "config.yaml"

settings = Config(config_file)
