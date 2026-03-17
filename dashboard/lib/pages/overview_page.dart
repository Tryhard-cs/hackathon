import 'package:flutter/material.dart';
import '../../../models/hvac_unit.dart';
import '../../../services/backend_service.dart';

class OverviewPage extends StatelessWidget {
  const OverviewPage({super.key});

  @override
  Widget build(BuildContext context) {
    return StreamBuilder<List<HvacUnit>>(
      stream: BackendService().getUnitsStream(),
      builder: (context, snapshot) {
        if (!snapshot.hasData) return const Center(child: CircularProgressIndicator());
        final units = snapshot.data!;
        
        // Calculate stats
        final totalPower = units.fold(0.0, (sum, item) => sum + (item.hvacState == 'OFF' ? 0 : item.powerKw));
        final openDoors = units.where((u) => u.doorOpen).toList();
        final totalCostPerHour = units.fold(0.0, (sum, item) => sum + (item.hvacState == 'OFF' ? 0 : item.hourlyCost));

        return ListView(
          padding: const EdgeInsets.all(24.0),
          children: [
            const Text("Global Statistics", style: TextStyle(fontSize: 28, fontWeight: FontWeight.bold)),
            const SizedBox(height: 20),
            Row(
              children: [
                _StatCard(title: "Active Power", value: "${totalPower.toStringAsFixed(1)} kW", icon: Icons.bolt, color: Colors.amber),
                _StatCard(title: "Est. Cost/Hr", value: "${totalCostPerHour.toStringAsFixed(2)} TND", icon: Icons.monetization_on, color: Colors.green),
                _StatCard(title: "Active Units", value: "${units.where((u) => u.hvacState != 'OFF').length} / ${units.length}", icon: Icons.devices, color: Colors.blue),
              ],
            ),
            const SizedBox(height: 30),
            if (openDoors.isNotEmpty) ...[
              Container(
                padding: const EdgeInsets.all(16),
                decoration: BoxDecoration(
                  color: Colors.red.shade50,
                  border: Border.all(color: Colors.red.shade200),
                  borderRadius: BorderRadius.circular(8),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      children: [
                        Icon(Icons.warning_amber_rounded, color: Colors.red[700]),
                        const SizedBox(width: 8),
                        Text("Alert: Doors Open (${openDoors.length})", style: TextStyle(color: Colors.red[900], fontWeight: FontWeight.bold, fontSize: 18)),
                      ],
                    ),
                    const SizedBox(height: 8),
                    ...openDoors.map((u) => Padding(
                      padding: const EdgeInsets.only(left: 32, bottom: 4),
                      child: Text("• ${u.buildingId} - ${u.zoneId} is open while AC is ${u.hvacState}", style: TextStyle(color: Colors.red[800])),
                    )),
                  ],
                ),
              ),
            ]
          ],
        );
      }
    );
  }
}

class _StatCard extends StatelessWidget {
  final String title;
  final String value;
  final IconData icon;
  final Color color;

  const _StatCard({required this.title, required this.value, required this.icon, required this.color});

  @override
  Widget build(BuildContext context) {
    return Expanded(
      child: Card(
        elevation: 2,
        child: Padding(
          padding: const EdgeInsets.all(20.0),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Icon(icon, color: color, size: 30),
              const SizedBox(height: 10),
              Text(title, style: TextStyle(color: Colors.grey[600])),
              Text(value, style: const TextStyle(fontSize: 24, fontWeight: FontWeight.bold)),
            ],
          ),
        ),
      ),
    );
  }
}