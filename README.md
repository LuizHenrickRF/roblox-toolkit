# Roblox Toolkit

Auditoria local em Python de ferramentas, bibliotecas de interface, extensões Blender e recursos visuais. Inventaria checkouts Git e calcula hashes SHA-256 dos plugins locais do Studio no Windows.

## Uso

Coloque seus checkouts em tools, ui-libraries, blender ou visual-assets. Cada pasta pode ter um report.json com um objeto JSON descrevendo seus recursos. Execute com Python 3.11+ e Git disponíveis.

    python verify_toolkit.py

O programa grava verification.json e retorna 1 se faltar algum dos quatro relatórios ou se houver JSON inválido. Um relatório presente não garante compatibilidade. Para comparar arquivos em project, forneça existing-project-baseline.json com caminhos relativos como chaves e hashes SHA-256 como valores.

Mantenha os relatórios locais. Eles podem conter caminhos e endereços de remotos. Não inclui plugins, modelos ou binários de terceiros.

## Licença

[MIT](LICENSE) · Copyright © 2026 LuizHenrickRF
