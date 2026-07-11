# setup:

## baixe o uv:
`powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`

## criar .venv e sincronizar as dependencias:
`uv sync`
`uv pip install ipykernel`

## ativar venv:
`.venv/scripts/activate`

## divertir-se