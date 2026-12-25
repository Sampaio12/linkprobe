# LinkProbe (pt-BR)

**Encontre links quebrados em arquivos Markdown, HTML e texto — offline por padrão, pronto para CI.**

Documentação apodrece em silêncio: página renomeada, imagem apagada, âncora movida. O LinkProbe varre um arquivo ou uma árvore inteira de documentação, extrai todos os links e verifica os que dá para verificar **sem sair da sua máquina**: arquivos internos, imagens e `#âncoras`. URLs externas só são acessadas quando você pede (`--external`).

## Instalação e uso

```bash
pip install .
linkprobe check examples/site   # a demo tem 1 link quebrado de propósito → exit 1
linkprobe check docs/           # exit 0 = nenhum link quebrado; 2 = erro de uso/config
```

Comandos: `check` (verifica) e `extract` (só lista). Relatórios em texto, JSON ou HTML (`--format`). Configuração validada em `linkprobe.json` (ver `linkprobe.example.json`). Zero dependências de runtime; Python 3.9+.

Detalhes completos, arquitetura e exemplos no [README.md](README.md) (inglês). Licença MIT — © 2026 Marcelo Sampaio Rego.
