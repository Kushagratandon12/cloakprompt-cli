"""Run the cloakprompt API with uvicorn."""

import os


def main():
    """
    Start the API server. Host and port come from CLOAKPROMPT_API_HOST / CLOAKPROMPT_API_PORT.
    """
    import uvicorn

    uvicorn.run(
        "cloakprompt.api.app:create_app",
        factory=True,
        host=os.environ.get("CLOAKPROMPT_API_HOST", "127.0.0.1"),
        port=int(os.environ.get("CLOAKPROMPT_API_PORT", "8000")),
    )


if __name__ == "__main__":
    main()
