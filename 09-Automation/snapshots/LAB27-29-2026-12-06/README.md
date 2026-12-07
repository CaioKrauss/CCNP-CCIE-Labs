# Coleta atual — LABs 27, 28 e 29

Quatro show running-config completos coletados em 06/12/2026, 22:48 America/Sao_Paulo, via consoles existentes do EVE-NG. Hostnames conferidos, início e término da configuração validados. Senhas e valores armazenados de autenticação foram substituídos por `<REDACTED>`; esses placeholders não são configurações utilizáveis sem fornecer credenciais localmente.

Somente leitura de configurações e diagnóstico, mais ajustes temporários de paginação/largura do terminal. Sem mudanças de roteamento, commit, salvamento, reboot ou clear BGP. Startup-config e persistência após reboot não foram verificadas.

Os equipamentos acumulam configuração de labs anteriores. Políticas PIC/EVPN/FlowSpec e VRFs antigas aparecem porque o snapshot é completo: isso não cria um LAB28 PIC nem valida novamente esses serviços. Não usar o backup como configuração mínima de um lab isolado.

Os testes históricos foram realizados em 03–04/12 UTC. Este snapshot posterior não prova o estado completo em cada etapa anterior. Os outputs atuais ficam separados das mensagens históricas e os horários do roteador são preservados sem convertê-los em horário de coleta.

- [R1 running](R1-running.cfg) / [outputs](R1-outputs.txt)
- [XR1 running](XR1-running.cfg) / [outputs](XR1-outputs.txt)
- [XR2 running](XR2-running.cfg) / [outputs](XR2-outputs.txt)
- [R2 running](R2-running.cfg) / [outputs](R2-outputs.txt)
