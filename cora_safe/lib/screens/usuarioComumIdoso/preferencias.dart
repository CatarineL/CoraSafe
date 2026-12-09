import 'package:cora_safe/screens/usuarioComumIdoso/categoriasitens.dart';
import 'package:flutter/material.dart';

class preferencias extends StatelessWidget {
  preferencias({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(
          "Preferências",
          style: TextStyle(color: Colors.white, fontSize: 18),
        ),
        backgroundColor: Colors.redAccent[400],
        iconTheme: IconThemeData(color: Colors.white),
      ),
      body: Container(
        padding: const EdgeInsets.all(24),
        child: Column(
          children: [
            ListTile(
              //leading: const Icon(Icons.account_circle),
              title: const Text('Tema'),
              subtitle: Text('Claro ou Escuro'),
              onTap: () {

              },
            ),
            Divider(),

            ListTile(
              title: const Text('Notificações'),
              subtitle: Text('Push, E-mail ou WhasApp'),
              onTap: () {},
            ),
            Divider(),

            ListTile(
              title: const Text('Unidades de Medida'),
              subtitle: Text('Kg, g, Ml'),
              onTap: () {

              },
            ),
            Divider(),

            ListTile(
              title: const Text('Categorias favoritas de Itens'),
              onTap: () {
                Navigator.push(
                  context,
                  MaterialPageRoute(builder: (context) => categoriasItens()),
                );
              },
            ),
            Spacer(),

            Padding(
              padding: const EdgeInsets.only(bottom: 16),
              child: Center(
                child: Text(
                  '©CoraSafe',
                  style: TextStyle(color: Colors.grey, fontSize: 13),
                ),
              ),
            ),

            const SizedBox(height: 24),
          ],
        ),
      ),
    );
  }
}
