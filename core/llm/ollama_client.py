import json
import urllib.request
import urllib.error


class OllamaClient:
    """
    Client for the local Ollama API.

    The actual model may be hosted remotely by Ollama Cloud
    when using a :cloud model.
    """

    def __init__(
        self,
        model="gpt-oss:120b-cloud",
        base_url="http://127.0.0.1:11434",
        timeout=300,
    ):
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def chat(
        self,
        message,
        system=None,
        temperature=0.2,
    ):
        messages = []

        if system:
            messages.append({
                "role": "system",
                "content": system,
            })

        messages.append({
            "role": "user",
            "content": message,
        })

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature,
            },
        }

        data = json.dumps(payload).encode("utf-8")

        request = urllib.request.Request(
            f"{self.base_url}/api/chat",
            data=data,
            headers={
                "Content-Type": "application/json",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(
                request,
                timeout=self.timeout,
            ) as response:

                result = json.loads(
                    response.read().decode("utf-8")
                )

            message_data = result.get("message", {})

            return {
                "success": True,
                "model": result.get(
                    "model",
                    self.model,
                ),
                "content": message_data.get(
                    "content",
                    "",
                ),
                "thinking": message_data.get(
                    "thinking",
                    "",
                ),
                "raw": result,
            }

        except urllib.error.HTTPError as error:
            body = error.read().decode(
                "utf-8",
                errors="replace",
            )

            return {
                "success": False,
                "error": (
                    f"HTTP {error.code}: {body}"
                ),
            }

        except Exception as error:
            return {
                "success": False,
                "error": str(error),
            }

    def status(self):
        try:
            request = urllib.request.Request(
                f"{self.base_url}/api/tags",
                method="GET",
            )

            with urllib.request.urlopen(
                request,
                timeout=10,
            ) as response:

                data = json.loads(
                    response.read().decode("utf-8")
                )

            models = [
                model.get("name")
                for model in data.get(
                    "models",
                    [],
                )
            ]

            return {
                "status": "ready",
                "model": self.model,
                "available": (
                    self.model in models
                ),
                "models": models,
            }

        except Exception as error:
            return {
                "status": "offline",
                "model": self.model,
                "error": str(error),
            }
