import 'package:cora_safe/classes/ProdutoProvider.dart';
import 'package:cora_safe/screens/usuarioIsflAsilo/relatorioMonitoramentoISFL.dart';
import 'package:cora_safe/screens/usuarioIsflAsilo/visualizarDispensaISFL.dart';
import 'package:cora_safe/screens/usuarioIsflAsilo/itensValidadeProximaISFL.dart';
import 'package:provider/provider.dart';
import 'package:flutter/material.dart';
import '../usuarioComumIdoso/adicionarItemCameraOuManual.dart';
import 'abrirCameraISFL.dart';

class Produtos extends StatelessWidget {
  Produtos({super.key});

  @override
  Widget build(BuildContext context) {
    final controller = context.watch<Produtoprovider>();

    return Scaffold(
      appBar: AppBar(
        title: Text(
          "Produtos",
          style: TextStyle(color: Colors.white, fontSize: 18),
        ),
        backgroundColor: Colors.redAccent[400],
        iconTheme: IconThemeData(color: Colors.white),
      ),
      body: Container(
        padding: EdgeInsets.all(24),
        child: Column(
          children: [
            ListTile(
              title: const Text(
                'Ativar câmera',
                style: TextStyle(
                  color: Colors.white,
                  fontWeight: FontWeight.bold,
                  fontSize: 15,
                ),
                textAlign: TextAlign.center,
              ),
              shape: RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(8),
              ),
              tileColor: Colors.red[300],
              onTap: () {},
            ),
            Divider(),
            SizedBox(height: 20),

            SizedBox(
              width: double.infinity,
              height: 60,
              child: ElevatedButton.icon(
                onPressed: () async {
                  await showDialog(
                    context: context,
                    builder: (BuildContext dialogContext) => AlertDialog(
                      icon: Image.asset(
                        'assets/images/exemploNF.JPG',
                        height: 200,
                      ),
                      title: Text('Dicas para uma boa captura'),
                      content: Text(
                        'Para uma boa qualidade de imagem, observe o exemplo acima e se atente as seguintes sugestões:\n 1) Tire a imagem em um lugar iluminado;\n 2) Tente enquadrar a imagem na vertical, no sentido da nota fiscal',
                        textAlign: TextAlign.justify,
                      ),
                      actions: [
                        TextButton(
                          onPressed: () => Navigator.pop(context, "Cancelar"),
                          style: TextButton.styleFrom(
                            backgroundColor: Colors.redAccent[400],
                          ),
                          child: Text(
                            "Cancelar",
                            style: TextStyle(color: Colors.white),
                          ),
                        ),
                        TextButton(
                          onPressed: () async {
                            Navigator.pop(dialogContext, "Entendi");
                            await abrirCameraISFL(context);
                          },
                          style: TextButton.styleFrom(
                            backgroundColor: Colors.redAccent[400],
                          ),
                          child: Text(
                            "Entendi",
                            style: TextStyle(color: Colors.white),
                          ),
                        ),
                      ],
                    ),
                  );
                },

                label: Text(
                  "Ler Lista",
                  style: TextStyle(fontWeight: FontWeight.bold),
                ),
                icon: Icon(Icons.document_scanner_sharp, size: 25),
                style: ElevatedButton.styleFrom(
                  backgroundColor: Colors.redAccent[400],
                  foregroundColor: Colors.white,
                  alignment: Alignment.center,
                  iconAlignment: IconAlignment.end,
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(12),
                  ),
                ),
              ),
            ),
            SizedBox(height: 5),

            SizedBox(
              width: double.infinity,
              height: 60,
              child: ElevatedButton.icon(
                onPressed: () async {
                  Navigator.push(
                    context,
                    MaterialPageRoute(
                      builder: (context) => adicionarItemCameraOuManual(),
                    ),
                  );
                },
                label: Text(
                  "Adicionar item",
                  style: TextStyle(fontWeight: FontWeight.bold),
                ),
                icon: Icon(Icons.add, size: 25),
                style: ElevatedButton.styleFrom(
                  backgroundColor: Colors.redAccent[400],
                  foregroundColor: Colors.white,
                  alignment: Alignment.center,
                  iconAlignment: IconAlignment.end,
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(12),
                  ),
                ),
              ),
            ),
            SizedBox(height: 15),
            Divider(),
            SizedBox(
              width: 350,
              height: 60,
              child: ElevatedButton.icon(
                onPressed: () {
                  Navigator.push(
                    context,
                    MaterialPageRoute(
                      builder: (context) => visualizacaoDispensaISFL(),
                    ),
                  );
                },
                icon: const Icon(Icons.shopping_cart_outlined),
                label: Text(
                  "Visualizar dispensa virtual",
                  style: TextStyle(fontWeight: FontWeight.bold),
                ),
                style: ElevatedButton.styleFrom(
                  backgroundColor: Colors.white,
                  foregroundColor: Colors.black,
                  alignment: Alignment.center,
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(12),
                  ),
                ),
              ),
            ),
            SizedBox(height: 10),

            SizedBox(
              width: 350,
              height: 60,
              child: ElevatedButton.icon(
                onPressed: () {
                  Navigator.push(
                    context,
                    MaterialPageRoute(
                      builder: (context) => itensValidadeProximaISFL(),
                    ),
                  );
                },
                icon: const Icon(Icons.calendar_month),
                label: Text(
                  "Validades Próximas",
                  style: TextStyle(fontWeight: FontWeight.bold),
                ),
                style: ElevatedButton.styleFrom(
                  backgroundColor: Colors.white,
                  foregroundColor: Colors.black,
                  alignment: Alignment.center,
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(12),
                  ),
                ),
              ),
            ),
            SizedBox(height: 10),

            SizedBox(
              width: 350,
              height: 60,
              child: ElevatedButton.icon(
                onPressed: () {
                  /*Navigator.push(
                    context,
                    MaterialPageRoute(
                      builder: (context) => itensFrequentes(),
                    ),
                  );*/
                },
                icon: const Icon(Icons.shopping_basket_outlined),
                label: Text(
                  "Itens Frequentes",
                  style: TextStyle(fontWeight: FontWeight.bold),
                ),
                style: ElevatedButton.styleFrom(
                  backgroundColor: Colors.white,
                  foregroundColor: Colors.black,
                  alignment: Alignment.center,
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(12),
                  ),
                ),
              ),
            ),
            SizedBox(height: 10),

            SizedBox(
              width: 350,
              height: 60,
              child: ElevatedButton.icon(
                onPressed: () {
                  Navigator.push(
                    context,
                    MaterialPageRoute(
                      builder: (context) => relatorioMonitoramentoISFL(),
                    ),
                  );
                },
                icon: const Icon(Icons.show_chart),
                label: Text(
                  "Painel de Economia",
                  style: TextStyle(fontWeight: FontWeight.bold),
                ),
                style: ElevatedButton.styleFrom(
                  backgroundColor: Colors.white,
                  foregroundColor: Colors.black,
                  alignment: Alignment.center,
                  shape: RoundedRectangleBorder(
                    borderRadius: BorderRadius.circular(12),
                  ),
                ),
              ),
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
