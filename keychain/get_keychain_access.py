import subprocess

def get_keychain_secret(service_name: str) -> str:
    result = subprocess.run(
        ["security", "find-generic-password", "-s", service_name, "-w"],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()

api_key = get_keychain_secret("my_openai_api_key")
print(f"Retrieved API Key: {api_key}")