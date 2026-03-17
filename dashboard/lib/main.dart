import 'package:flutter/material.dart';
import 'package:supabase_flutter/supabase_flutter.dart';
import 'ui/dashboard_shell.dart';

Future<void> main() async {
  await Supabase.initialize(
    url: 'https://obhzvaxdywvyealogejk.supabase.co',
    anonKey: 'sb_publishable_PKiXo4QCsGIwBMYKikOyjQ_Tlm4TBpt',
  );
  runApp(const MyApp());
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Smart HVAC Dashboard',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        useMaterial3: true,
        colorScheme: ColorScheme.fromSeed(
          seedColor: Colors.teal,
          brightness: Brightness.light,
        ),
        scaffoldBackgroundColor: Colors.grey[50],
      ),
      home: const DashboardShell(),
    );
  }
}
