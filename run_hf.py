import os
from datetime import datetime
from huggingface_hub import InferenceClient


HF_TOKEN = os.environ.get("HF_TOKEN", "")
MODEL = "Qwen/Qwen2.5-7B-Instruct"
USER_MESSAGE = "你好，请用中文简短介绍一下你自己。"


def send_to_hf(api_key, model, message):
    print(f"[初始化 InferenceClient] ...")
    client = InferenceClient(token=api_key)

    print(f"[请求模型] {model}")
    print(f"[发送消息] {message}")
    print(f"[API Key] {api_key[:4]}...{api_key[-4:]}")
    print()

    try:
        result = client.chat_completion(
            model=model,
            messages=[
                {"role": "system", "content": "你是一个有帮助的AI助手，请用中文回答。"},
                {"role": "user", "content": message}
            ],
            max_tokens=512,
            temperature=0.7
        )

        content = result.choices[0].message.content
        if hasattr(result, 'usage') and result.usage:
            usage = result.usage
            print(f"[Token使用] prompt={getattr(usage, 'prompt_tokens', 'N/A')}, "
                  f"completion={getattr(usage, 'completion_tokens', 'N/A')}, "
                  f"total={getattr(usage, 'total_tokens', 'N/A')}")

        return content.strip()

    except Exception as e:
        print(f"[错误] {type(e).__name__}: {e}")
        return None


if __name__ == "__main__":
    if not HF_TOKEN:
        print("[错误] 未设置HF_TOKEN环境变量")
        exit(1)

    print("=" * 50)
    print("  Hugging Face AI 调用测试")
    print(f"  时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 50)
    print()

    result = send_to_hf(HF_TOKEN, MODEL, USER_MESSAGE)

    print()
    print("=" * 50)
    if result:
        print("[AI响应]")
        print("=" * 50)
        print(result)

        output_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hf_output.txt")
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"模型: {MODEL}\n")
            f.write(f"用户消息: {USER_MESSAGE}\n")
            f.write(f"{'=' * 50}\n")
            f.write(f"AI响应:\n{result}\n")
        print()
        print(f"[输出已保存至] {output_file}")
    else:
        print("[失败] 未能获取AI响应")
