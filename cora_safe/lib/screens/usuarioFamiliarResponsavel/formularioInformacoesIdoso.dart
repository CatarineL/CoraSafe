import 'package:cora_safe/classes/NotificacaoVinculoProvider.dart';
import 'package:cora_safe/classes/UsuarioFamiliarProvider.dart';
import 'package:cora_safe/classes/UsuarioProvider.dart';
import 'package:cora_safe/classes/VinculoUsuarioFamiliarUsuarioIdosoProvider.dart';
import 'package:cora_safe/screens/usuarioFamiliarResponsavel/criarSenhaUserResponsavel.dart';
import 'package:cora_safe/screens/usuarioFamiliarResponsavel/loginUserFamiliar.dart';
import 'package:cora_safe/screens/usuarioFamiliarResponsavel/menuPrincipalUserResponsavel.dart';
import 'package:flutter/material.dart';
import 'package:mask_text_input_formatter/mask_text_input_formatter.dart';
import 'package:provider/provider.dart';

class FormularioInformacoesIdoso extends StatelessWidget {
  FormularioInformacoesIdoso({super.key});

  TextEditingController _cpfIdoso = TextEditingController();

  @override
  Widget build(BuildContext context) {
    final controllerUserComum = context.read<Usuarioprovider>();
    final controllerUserFamiliar = context.read<UsuariofamiliarProvider>();
    final controllerVinculoUsuarioFamiliarUsuarioIdoso = context
        .read<VinculoUsuarioFamiliarUsuarioIdosoProvider>();
    final controllerNotificacaoVinculo = context
        .read<NotificacaoVinculoProvider>();

    var mascaraCPF = new MaskTextInputFormatter(
      mask: '###.###.###-##',
      filter: {"#": RegExp(r'[0-9]')},
      type: MaskAutoCompletionType.lazy,
    );

    return Scaffold(
      body: SingleChildScrollView(
        child: Container(
          padding: const EdgeInsets.all(8),
          child: Column(
            children: [
              Padding(
                padding: const EdgeInsets.symmetric(
                  horizontal: 8,
                  vertical: 16,
                ),
                child: TextFormField(
                  inputFormatters: [mascaraCPF],
                  controller: _cpfIdoso,
                  decoration: const InputDecoration(
                    border: UnderlineInputBorder(),
                    labelText: 'CPF do Idoso:',
                  ),
                ),
              ),

              SizedBox(
                width: double.infinity,
                height: 55,
                child: ElevatedButton(
                  onPressed: () async {
                    final idUsuario_fk = await controllerUserComum.buscaCPF(
                      _cpfIdoso.text,
                    );

                    if (idUsuario_fk != null) {
                      await controllerVinculoUsuarioFamiliarUsuarioIdoso
                          .criarVinculoUsuarioFamiliarIdoso(
                            int.parse(
                              controllerUserFamiliar.idUsuarioFamiliar.text,
                            ),
                            idUsuario_fk,
                          );

                      await controllerNotificacaoVinculo
                          .criarNotificacaoVinculo(
                            idUsuario_fk,
                            int.parse(
                              controllerUserFamiliar.idUsuarioFamiliar.text,
                            ),
                          );
                      print(
                        'Teste disso ${idUsuario_fk} e ${int.parse(controllerUserFamiliar.idUsuarioFamiliar.text)}',
                      );
                    }
                    Navigator.push(
                      context,
                      MaterialPageRoute(
                        builder: (context) => LoginUserFamiliar(),
                      ),
                    );
                  },
                  style: ElevatedButton.styleFrom(
                    backgroundColor: Colors.redAccent[400],
                    foregroundColor: Colors.white,
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(12),
                    ),
                  ),
                  child: const Text("Continuar"),
                ),
              ),

              const SizedBox(height: 24),
            ],
          ),
        ),
      ),
    );
  }
}
