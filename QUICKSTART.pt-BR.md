[Windows · Português do Brasil](docs/pt-BR.md)

[**Instalar com IA**](https://aihub.centurymin.com/pt-br/#agent-install)

> Instale o AI Hub Community neste computador seguindo https://aihub.centurymin.com/ai-install.md. Verifique o download e preserve meus dados e configurações. Ajude-me a escolher um projeto, conecte este cliente e confira a resposta de transferência do MCP local.

A primeira versão tem como alvo o Windows 11 x64. Windows 10, Windows em ARM, macOS, Linux e outros sistemas ainda não foram validados. Não há garantia de compatibilidade. O suporte técnico está previsto apenas para Windows 11 x64.

[**Baixar para Windows · 0.3.1**](https://github.com/Code0x54/aihub-community/releases/download/v0.3.1/AIHub-Community.exe)

**0.3.1** · Abra o AI Hub pelo menu Iniciar. Para remover, acesse Configurações → Aplicativos → Aplicativos instalados → AI Hub Community → Desinstalar. Os dados do MyHub são mantidos por padrão.

A partir da versão 0.2.7 para Windows, o AI Hub abre em uma janela própria. Clique em × para sair. Quando uma atualização estiver pronta, você pode instalá-la e reiniciar o aplicativo na hora ou deixar para depois.

**[Abrir cópias na nuvem ↗](https://aihub.centurymin.com/billing/cloud)** · Leia o último resumo no celular mesmo com o PC desligado. A versão Community inclui um projeto e a Pro inclui dez.

Em Web e celular do aplicativo para Windows, selecione as notas, decisões e a próxima etapa. Confira o conteúdo, entre com o Google e digite o código de uso único no aplicativo para enviar. Use a mesma conta no celular.

Na versão 0.2.3 ou 0.2.4, feche o AI Hub e atualize uma vez na mesma pasta. A partir da 0.2.5, o aplicativo para Windows verifica atualizações assinadas no GitHub uma vez por dia ao iniciar. Abra o Pro no aplicativo e mantenha a aba aberta. O Pro será aberto automaticamente após a confirmação do pagamento.

A instalação inicial requer internet para baixar Python e dependências do NuGet e do PyPI. Depois disso, o Community funciona offline sem conta.

CLI · Python 3.12

# Primeiros passos com o AI Hub Community

[English](README.md) · [한국어](QUICKSTART.ko.md) · [日本語](QUICKSTART.ja.md) · [简体中文](QUICKSTART.zh-CN.md) · [Español](QUICKSTART.es.md) · [Português (Brasil)](QUICKSTART.pt-BR.md) · [Français](QUICKSTART.fr.md) · [Deutsch](QUICKSTART.de.md)

Um assistente informou que concluiu a implantação, mas o teste de recuperação ainda está pendente. Neste exemplo, você vai **adiar o lançamento** e conferir como essa decisão aparece para quem retomar o trabalho.

Use o Windows x64 e o Python 3.12. Extraia o código em uma nova pasta com permissão de gravação e abra o PowerShell na pasta que contém o arquivo `demo.py`. A instalação pode baixar os pacotes necessários. Depois disso, você pode testar o exemplo sem conexão com a internet e sem uma conta de IA.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --only-binary=:all: -r requirements.lock
.\.venv\Scripts\python.exe -m pip install --no-build-isolation --no-deps .
.\.venv\Scripts\python.exe -I -X utf8 demo.py
```

## Como confirmar a decisão

1. `Review reason:` — Leia a proposta. Se concordar, informe o motivo, por exemplo `Vamos aguardar o teste de recuperação.`, e pressione Enter.
2. `Type project ID to confirm:` — Digite `atlas` e pressione Enter. Para cancelar antes da confirmação, pressione Ctrl+C.

Outro processo lê a decisão aprovada. As duas linhas abaixo indicam que o lançamento foi adiado e que o próximo passo é executar o teste de recuperação.

```text
Approved decision: Hold the release
Next action: Run the recovery test
```

O exemplo não faz uma implantação real. Cada execução cria uma pasta com o prefixo `handoff-`. O arquivo JSON indicado na última linha contém os dados de um único projeto. Para restaurar todos os projetos, faça um backup completo.

[Conexão via MCP, backup e restauração (em inglês)](OPERATIONS.md)
