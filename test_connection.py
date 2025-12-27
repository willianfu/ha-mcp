import asyncio
import logging
from src.ha_client import ha_client

# 配置日志以便查看过程
logging.basicConfig(level=logging.INFO)

async def main():
    print("正在测试 Home Assistant 连接...")
    print(f"URL: {ha_client.ws_url}")
    print(f"Token: {ha_client.token[:10]}...")

    # 在后台启动连接
    task = asyncio.create_task(ha_client.connect())
    
    # 等待几秒钟以便连接建立
    print("等待连接...")
    for _ in range(5):
        await asyncio.sleep(1)
        if ha_client._connected:
            break
    
    if ha_client._connected:
        print("✅ 连接成功！")
        
        try:
            print("正在获取配置...")
            config = await ha_client.get_config()
            print(f"版本: {config.get('version', '未知')}")
            
            print("正在获取实体数量...")
            states = await ha_client.get_states()
            print(f"找到 {len(states)} 个实体。")
            
        except Exception as e:
            print(f"❌ 执行命令时出错: {e}")
            
    else:
        print("❌ 连接失败。请检查 config.yaml 中的 URL 和 Token。")

    # 取消循环任务
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass

if __name__ == "__main__":
    asyncio.run(main())
