# AI Hub Community · Português do Brasil

[**Instalar com IA**](https://aihub.centurymin.com/pt-br/#agent-install)

> Instale o AI Hub Community neste computador seguindo https://aihub.centurymin.com/ai-install.md. Verifique o download e preserve meus dados e configurações. Ajude-me a escolher um projeto, conecte este cliente e confira a resposta de transferência do MCP local.

[**Baixar para Windows · 0.3.1**](https://github.com/Code0x54/aihub-community/releases/download/v0.3.1/AIHub-Community.exe) · [**Começar pelo código-fonte**](../QUICKSTART.pt-BR.md)

**0.3.1** · Abra o AI Hub pelo menu Iniciar. Para remover, acesse Configurações → Aplicativos → Aplicativos instalados → AI Hub Community → Desinstalar. Os dados do MyHub são mantidos por padrão.

A partir da versão 0.2.7 para Windows, o AI Hub abre em uma janela própria. Clique em × para sair. Quando uma atualização estiver pronta, você pode instalá-la e reiniciar o aplicativo na hora ou deixar para depois.

**[Abrir cópias na nuvem ↗](https://aihub.centurymin.com/billing/cloud)** · Leia o último resumo no celular mesmo com o PC desligado. A versão Community inclui um projeto e a Pro inclui dez.

Em Web e celular do aplicativo para Windows, selecione as notas, decisões e a próxima etapa. Confira o conteúdo, entre com o Google e digite o código de uso único no aplicativo para enviar. Use a mesma conta no celular.

Na versão 0.2.3 ou 0.2.4, feche o AI Hub e atualize uma vez na mesma pasta. A partir da 0.2.5, o aplicativo para Windows verifica atualizações assinadas no GitHub uma vez por dia ao iniciar. Abra o Pro no aplicativo e mantenha a aba aberta. O Pro será aberto automaticamente após a confirmação do pagamento.

SHA256SUMS se aplica apenas ao EXE separado. Confira o ZIP do código-fonte com a soma de verificação fornecida separadamente com o arquivo.

[English](en.md) · [한국어](ko.md) · [日本語](ja.md) · [简体中文](zh-CN.md) · [Deutsch](de.md) · [Français](fr.md) · [Español](es.md) · [Português do Brasil](pt-BR.md)

## Download e requisitos

A primeira versão tem como alvo o Windows 11 x64. Windows 10, Windows em ARM, macOS, Linux e outros sistemas ainda não foram validados. Não há garantia de compatibilidade. O suporte técnico está previsto apenas para Windows 11 x64.

### Baixar para Windows

`AIHub-Community.exe` · [EXE SHA-256](../SHA256SUMS) · ≥ 1 GiB · .NET Framework 4.8 · Edge / Chrome

Versão prévia sem assinatura. Confira a soma de verificação antes de instalar.

## Instalação

A instalação inicial requer internet para baixar Python e dependências do NuGet e do PyPI. Depois disso, o Community funciona offline sem conta. Escolha uma pasta local privada. Não é preciso ser administrador. Os atalhos são opcionais.

**Instalar** → **Abrir AI Hub** → Novo projeto → Primeira nota → Conexões de IA

Opções de instalação · Procurar / Atalho na área de trabalho · Pular guia · Primeiros passos

![Instalação](images/setup-pt-BR.png)

## Exemplo em cinco minutos

**Abrir exemplo** → **Revisão** → **Aprovar** / **Rejeitar**

Leia a proposta, informe o motivo e confirme. Confira a decisão na tela inicial. Não é preciso ter conta.

![Exemplo · Preparar lançamento](images/home-pt-BR.png)

## Conexão com IA · MCP

Instale o cliente de sua escolha separadamente. Abra o perfil do projeto e peça um resumo para retomar o trabalho. Crie perfis só para este projeto sem alterar os padrões dos apps.

**Conexões de IA** → **Configurar** → **Abrir o Codex** / **Abrir o Claude Code** → Copiar pergunta → Repetir diagnóstico

Sua sessão e preferências atuais da CLI podem ser usadas. As configurações globais não serão alteradas.

**Web e celular** · O ChatGPT não se conecta automaticamente. Envie os registros selecionados e adicione esta URL MCP via OAuth em um aplicativo compatível. https://mcp.centurymin.com/mcp

O diagnóstico local não faz login. Os apps podem enviar dados ao provedor e gerar cobranças.

## Backup e restauração

**Backup e restauração** → **Fazer backup agora** → **Restaurar como cópia**

Salve registros, decisões e revisões. A restauração cria uma cópia e mantém o original. Confirme que a cópia está ativa e reabra as sessões com o perfil dela. Guarde um backup protegido em outro disco.

`MyHub/data` · `MyHub/recovered-*` · `MyHub/connections`

## Privacidade

Os dados ficam em MyHub. Não enviamos estatísticas de uso. Confira o que compartilha com seu aplicativo de IA. O diagnóstico local não faz login. Os apps podem enviar dados ao provedor e gerar cobranças.

## Dúvidas frequentes e solução de problemas

Funciona offline? Sim. Em caso de falha, feche as sessões, verifique a permissão de gravação e tente de novo no mesmo local. Faça backup antes de atualizar.

- **Instalar ou reparar** — Verifique a permissão de gravação e o espaço livre e tente novamente. Preserve MyHub.
- **Recuperar atualização interrompida** — Os dados e backups de MyHub serão mantidos. Feche o AI Hub e os aplicativos conectados.
- **Desinstalar** — O AI Hub será fechado automaticamente. Os registros, backups e ajustes de MCP ficarão no MyHub. A assinatura continuará ativa.

A primeira versão tem como alvo o Windows 11 x64. Windows 10, Windows em ARM, macOS, Linux e outros sistemas ainda não foram validados. Não há garantia de compatibilidade. O suporte técnico está previsto apenas para Windows 11 x64.

## Notas da versão · 0.2.5

Oito idiomas, revisão local e prévia do instalador para Windows.

A primeira versão tem como alvo o Windows 11 x64. Windows 10, Windows em ARM, macOS, Linux e outros sistemas ainda não foram validados. Não há garantia de compatibilidade. O suporte técnico está previsto apenas para Windows 11 x64.

[Recuperação offline da versão instalada (em inglês)](../SUPPORT.md#windows-offline-recovery)

[Community / Pro](EDITIONS.md) · [CLI](../OPERATIONS.md)


### Abrir cópias na nuvem · 0.2.6

Somente o ID do projeto, a versão e os textos selecionados são enviados manualmente. O servidor pode descriptografar esses dados. O acesso expira em 30 dias e as cópias vencidas são removidas a cada 30 minutos. A IA conectada pode ler novas cópias por até sete dias após a autorização. Revogar o acesso ou apagar uma cópia não altera o projeto local. Não envie dados confidenciais.

MCP (OAuth) · https://mcp.centurymin.com/mcp · handoff / search
