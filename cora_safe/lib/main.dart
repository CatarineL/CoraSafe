import 'package:cora_safe/classes/DoacaoProvider.dart';
import 'package:cora_safe/classes/InstituicaoCFLProvider.dart';
import 'package:cora_safe/classes/InstituicaoSFLProvider.dart';
import 'package:cora_safe/classes/MedicamentoProvider.dart';
import 'package:cora_safe/classes/NotificacaoProvider.dart';
import 'package:cora_safe/classes/NotificacaoVinculoProvider.dart';
import 'package:cora_safe/classes/ProdutoProvider.dart';
import 'package:cora_safe/classes/RelatorioSemanalProvider.dart';
import 'package:cora_safe/classes/RestricaoUsuarioProvider.dart';
import 'package:cora_safe/classes/VinculoUsuarioFamiliarUsuarioIdosoProvider.dart';
import 'classes/Doacao.dart';
import 'classes/Notificacao.dart';
import 'classes/RelatorioSemanalSugestaoPratoProvider.dart';
import 'classes/SugestaoPratoISFLProvider.dart';
import 'classes/SugestaoPratosProvider.dart';
import 'classes/SugestaoPratoUsuarioProvider.dart';
import 'package:cora_safe/classes/UsuarioFamiliarProvider.dart';
import 'package:cora_safe/screens/usuarioComumIdoso/loginUserComum.dart';
import "package:provider/provider.dart";
import 'package:flutter/material.dart';
import 'classes/UsuarioProvider.dart';
import 'package:flutter/services.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'classes/servicoNotificacao.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await NotificationService().initialize();

  await SystemChrome.setPreferredOrientations([DeviceOrientation.portraitUp]);

  runApp(
    MultiProvider(
      providers: [
        ChangeNotifierProvider(create: (_) => Usuarioprovider()),
        ChangeNotifierProvider(create: (_) => UsuariofamiliarProvider()),
        ChangeNotifierProvider(create: (_) => InstituicaosflProvider()),
        ChangeNotifierProvider(create: (_) => Produtoprovider()),
        ChangeNotifierProvider(create: (_) => MedicamentoProvider()),
        ChangeNotifierProvider(create: (_) => TipoRestricaoUsuarioProvider()),
        ChangeNotifierProvider(create: (_) => NotificacaoProvider()),
        ChangeNotifierProvider(create: (_) => Instituicaocflprovider()),
        ChangeNotifierProvider(create: (_) => Sugestaopratosprovider()),
        ChangeNotifierProvider(create: (_) => SugestaoPratoUsuarioProvider()),
        ChangeNotifierProvider(create: (_) => SugestaoPratoISFLProvider()),
        ChangeNotifierProvider(
          create: (_) => VinculoUsuarioFamiliarUsuarioIdosoProvider(),
        ),
        ChangeNotifierProvider(create: (_) => NotificacaoVinculoProvider()),
        Provider(create: (_) => Doacao()),
        ChangeNotifierProvider(create: (_) => DoacaoProvider()),
        ChangeNotifierProvider(create: (_) => RelatorioSemanalProvider()),
        ChangeNotifierProvider(
          create: (_) => RelatorioSemanalSugestaoPratoProvider(),
        ),
        Provider(create: (_) => Notificacao()),
      ],
      child: MyApp(),
    ),
  );
}

class MyApp extends StatelessWidget {
  MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      localizationsDelegates: const [
        GlobalMaterialLocalizations.delegate,
        GlobalWidgetsLocalizations.delegate,
        GlobalCupertinoLocalizations.delegate,
      ],

      supportedLocales: const [Locale('pt', 'BR')],

      themeMode: ThemeMode.light,
      theme: ThemeData(
        brightness: Brightness.light,
        scaffoldBackgroundColor: Colors.white,
        useMaterial3: true,
      ),
      home: LoginUserComum(),
    );
  }
}
