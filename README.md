# ScrewAttack Games Agent

Agente de IA que prepara publicaciones de videojuegos retro: consulta precios,
redacta y valida el resultado antes de entregarlo.

## Estado
Día 1: ciclo de agente sin framework, con precios **simulados**.

```text
producto -> modelo -> buscar_precio -> modelo -> validación en código -> JSON
                         ^___________ corrige si falla ___________|
```

## Uso
```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env           # agrega tu API key
python src/agent.py "Super Mario World SNES, sin caja"
pytest                         # no usa la API
```

## Roadmap
- [x] Ciclo de agente, herramienta y validación
- [ ] Flujo en LangGraph con rutas y reintentos
- [ ] Aprobación humana y checkpoints
- [ ] Servidor MCP de inventario y precios
- [ ] Trazas y evaluación con 20 productos
- [ ] Despliegue y video demo
