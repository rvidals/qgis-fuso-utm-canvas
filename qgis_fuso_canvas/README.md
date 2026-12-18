# Fuso UTM no Canvas

Plugin QGIS que mantem visivel no canvas a zona UTM e o hemisferio da area de trabalho.

## Comportamento

- Calcula a zona UTM e o hemisferio pelo centro da extensao atualmente visivel no canvas, independentemente do CRS do projeto.
- Exibe o CRS do projeto abaixo da zona UTM; essa segunda linha pode ser ativada ou desativada no menu do plugin e a escolha fica salva.
- O semaforo vem ativado por padrao: fundo verde quando a zona/hemisferio do CRS UTM do projeto coincide com o centro visivel e vermelho quando diferem.
- Permite desativar o semaforo e configurar as cores de mesmo/diferente fuso e a cor neutra. Para CRS de projeto que nao sejam UTM, usa a cor neutra.
- A transparencia vem ativada por padrao em 20% e pode ser desligada ou ajustada de 0% a 100%.
- Atualiza a indicacao quando o CRS ou a extensao do mapa muda.
- Abre uma janela de configuracoes com abas **Geral** e **Aparencia** para controlar visibilidade, CRS do projeto, posicao, tamanho da fonte e cores.
- Guarda as preferencias nas configuracoes do QGIS.
- Usa o globo fornecido como icone do plugin.

Abra **Plugins > Fuso UTM no Canvas > Configuracoes...** para ajustar as opcoes.

## Instalacao pelo ZIP

No QGIS, abra **Complementos > Gerenciar e Instalar Complementos...**, escolha **Instalar a partir do ZIP**, selecione `qgis_fuso_canvas.zip` e confirme.

Se o QGIS nao aceitar a instalacao direta do ZIP, extraia a pasta `qgis_fuso_canvas` para a pasta `python/plugins` do perfil ativo do QGIS e reinicie o aplicativo.

## Observacao

O fuso indicado representa o centro da extensao visivel, nao necessariamente todas as feicoes exibidas. Se a area visivel cruzar o limite entre zonas UTM, a zona do centro pode nao representar toda a area.
