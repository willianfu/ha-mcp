import json
import asyncio
from typing import List
try:
    from .mcp_server import mcp, logger
    from .ha_client import ha_client
    from mcp.types import TextContent
except ImportError:
    from mcp_server import mcp, logger
    from ha_client import ha_client
    from mcp.types import TextContent

# 全局任务引用，确保只启动一次循环
_ha_task = None

async def ensure_connection():
    """
    确保 HA 客户端连接循环正在运行，并等待连接就绪。
    """
    global _ha_task
    
    # 启动连接任务（如果尚未启动）
    if _ha_task is None or _ha_task.done():
        logger.info("正在启动 Home Assistant 连接循环...")
        _ha_task = asyncio.create_task(ha_client.connect())
    
    # 等待实际连接建立
    try:
        await ha_client.wait_until_connected(timeout=10.0)
    except Exception as e:
        logger.error(f"确保连接时出错: {e}")
        # 这里不抛出异常，让后续的 send_command 尝试再次处理或报错

@mcp.tool()
async def list_devices() -> List[TextContent]:
    """
    列出 Home Assistant 中的所有设备及其信息。
    
    提示:
    - 用于发现设备列表、检查所有设备状态。
    - 如果你知道具体的 device_id，请优先使用 get_device 工具。
    - 返回结果是包含所有设备对象的 JSON 列表字符串。
    """
    await ensure_connection()
    try:
        devices = await ha_client.get_devices()
        # 过滤字段，只保留 entity_id, state, attributes
        filtered_devices = []
        for device in devices:
            filtered_devices.append({
                "area_id": device.get("area_id"),
                "device_id": device.get("id"),
                "manufacturer": device.get("manufacturer"),
                "model": device.get("model"),
                "sw_version": device.get("sw_version"),
                "via_device_id": device.get("via_device_id"),
                "identifiers": device.get("identifiers", [])
            })
        return [TextContent(type="text", text=json.dumps(filtered_devices, ensure_ascii=False))]
    except Exception as e:
        return [TextContent(type="text", text=f"获取设备时出错: {str(e)}")]

@mcp.tool()
async def get_device_entities(device_id: str) -> List[TextContent]:
    """
    根据设备id获取设备关联的所有实体。
    
    参数:
        device_id: 设备的 ID (例如 '886d865f6a3ffaffee5e503ab81c4851')
        
    提示:
    - 用于查询设备下所有关联的实体（传感器、灯光、开关等）。
    - 返回结果是包含所有实体对象的 JSON 列表字符串。
    """
    await ensure_connection()
    try:
        entities = await ha_client.get_device_entities(device_id)
        return [TextContent(type="text", text=json.dumps(entities, ensure_ascii=False))]
    except Exception as e:
        return [TextContent(type="text", text=f"获取设备实体时出错: {str(e)}")]


@mcp.tool()
async def list_entities() -> List[TextContent]:
    """
    列出 Home Assistant 中的所有实体及其当前状态和属性。
    
    提示:
    - 用于发现设备列表、检查所有设备状态。
    - 如果你知道具体的 entity_id，请优先使用 get_entity 工具。
    - 返回结果是包含所有实体状态对象的 JSON 列表字符串。
    """
    await ensure_connection()
    try:
        states = await ha_client.get_states()
        # 过滤字段，只保留 entity_id, state, attributes
        filtered_states = []
        for state in states:
            filtered_states.append({
                "entity_id": state.get("entity_id"),
                "state": state.get("state"),
                "attributes": state.get("attributes", {})
            })
        return [TextContent(type="text", text=json.dumps(filtered_states, ensure_ascii=False))]
    except Exception as e:
        return [TextContent(type="text", text=f"获取实体时出错: {str(e)}")]

@mcp.tool()
async def get_entity(entity_id: str) -> List[TextContent]:
    """
    获取特定实体的详细状态和属性。
    
    参数:
        entity_id: 实体的 ID (例如 'light.living_room', 'sensor.temperature')
        
    提示:
    - 用于查询单个设备的详细信息（状态、属性、最后更新时间等）。
    - 相比 list_entities，此工具消耗资源更少，响应更快。
    """
    await ensure_connection()
    try:
        states = await ha_client.get_states()
        for state in states:
            if state['entity_id'] == entity_id:
                return [TextContent(type="text", text=str(state))]
        return [TextContent(type="text", text=f"未找到实体 {entity_id}。")]
    except Exception as e:
        return [TextContent(type="text", text=f"获取实体时出错: {str(e)}")]

@mcp.tool()
async def get_areas() -> List[TextContent]:
    """
    获取 Home Assistant 实例的区域位置列表。
    
    提示:
    - 用于查询所有已配置的区域位置（例如 'Living Room', 'Bedroom'）。
    - 返回结果是包含所有区域对象的 JSON 列表字符串。
    """
    await ensure_connection()
    try:
        areas = await ha_client.get_areas()
        return [TextContent(type="text", text=json.dumps(areas, ensure_ascii=False))]
    except Exception as e:
        return [TextContent(type="text", text=f"获取区域位置时出错: {str(e)}")]



@mcp.tool()
async def call_service(domain: str, service: str, service_data: str = "{}", target: str = "{}") -> List[TextContent]:
    """
    调用 Home Assistant 服务来控制设备。
    
    参数:
        domain: 服务域 (例如 'light', 'switch', 'media_player')
        service: 服务名称 (例如 'turn_on', 'turn_off', 'toggle')
        service_data: 服务参数数据的 JSON 字符串 (例如 '{"brightness": 255, "color_name": "red"}')
        target: 目标的 JSON 字符串 (例如 '{"entity_id": "light.living_room"}')
        
    提示:
    - 所有的参数值必须是 JSON 字符串格式，特别是 service_data 和 target。
    - 示例 1 (开灯): domain="light", service="turn_on", target='{"entity_id": "light.bed"}'
    - 示例 2 (设置亮度): domain="light", service="turn_on", service_data='{"brightness": 128}', target='{"entity_id": "light.bed"}'
    """
    await ensure_connection()
    try:
        data_dict = json.loads(service_data)
        target_dict = json.loads(target)
        
        result = await ha_client.call_service(domain, service, data_dict, target_dict)
        return [TextContent(type="text", text=f"服务调用成功。上下文: {result}")]
    except Exception as e:
        return [TextContent(type="text", text=f"调用服务时出错: {str(e)}")]

@mcp.tool()
async def render_template(template: str) -> List[TextContent]:
    """
    在 Home Assistant 服务器上渲染 Jinja2 模板。
    
    参数:
        template: Jinja2 模板字符串。
        
    提示:
    - 用于执行复杂的数据查询或逻辑运算。
    - 示例: "{{ states('sensor.temperature') }}" 或 "{{ is_state('light.living_room', 'on') }}"
    """
    await ensure_connection()
    try:
        result = await ha_client.render_template(template)
        return [TextContent(type="text", text=str(result))]
    except Exception as e:
        return [TextContent(type="text", text=f"渲染模板时出错: {str(e)}")]

@mcp.tool()
async def fire_event(event_type: str, event_data: str = "{}") -> List[TextContent]:
    """
    在 Home Assistant 事件总线上触发事件。
    
    参数:
        event_type: 事件名称 (例如 'custom_event')
        event_data: 事件数据的 JSON 字符串 (例如 '{"key": "value"}')
        
    提示:
    - 通常用于触发自动化或通知自定义集成。
    - 确保 event_data 是有效的 JSON 字符串。
    """
    await ensure_connection()
    try:
        data_dict = json.loads(event_data)
        await ha_client.fire_event(event_type, data_dict)
        return [TextContent(type="text", text=f"事件 {event_type} 已触发。")]
    except Exception as e:
        return [TextContent(type="text", text=f"触发事件时出错: {str(e)}")]

@mcp.tool()
async def get_config() -> List[TextContent]:
    """
    获取 Home Assistant 的核心配置信息。
    
    提示:
    - 返回包含经纬度、单位系统、时区、组件白名单等信息的 JSON。
    - 用于了解 HA 实例的基础环境。
    """
    await ensure_connection()
    try:
        config = await ha_client.get_config()
        return [TextContent(type="text", text=str(config))]
    except Exception as e:
        return [TextContent(type="text", text=f"获取配置时出错: {str(e)}")]

@mcp.tool()
async def get_services() -> List[TextContent]:
    """
    列出 Home Assistant 中所有可用的服务详情。
    
    提示:
    - 返回结果包含所有域（domain）及其下的服务（services）。
    - 用于查询某个服务需要哪些参数（fields）。
    - 数据量较大，建议先明确要查询的 domain。
    """
    await ensure_connection()
    try:
        services = await ha_client.get_services()
        return [TextContent(type="text", text=str(services))]
    except Exception as e:
        return [TextContent(type="text", text=f"获取服务列表时出错: {str(e)}")]
