import 'package:flutter/material.dart';
import '../../models/hvac_unit.dart';
import '../../services/backend_service.dart';
import 'unit_detail_page.dart';

class FleetPage extends StatelessWidget {
  const FleetPage({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text("AC Fleet Management")),
      body: StreamBuilder<List<HvacUnit>>(
        stream: BackendService().getUnitsStream(),
        builder: (context, snapshot) {
          if (!snapshot.hasData) return const Center(child: CircularProgressIndicator());
          
          return GridView.builder(
            padding: const EdgeInsets.all(16),
            gridDelegate: const SliverGridDelegateWithMaxCrossAxisExtent(
              maxCrossAxisExtent: 400,
              childAspectRatio: 1.5,
              crossAxisSpacing: 16,
              mainAxisSpacing: 16,
            ),
            itemCount: snapshot.data!.length,
            itemBuilder: (context, index) {
              final unit = snapshot.data![index];
              return GestureDetector(
                onTap: () {
                  Navigator.push(context, MaterialPageRoute(builder: (_) => UnitDetailPage(unitId: unit.id)));
                },
                child: Card(
                  clipBehavior: Clip.antiAlias,
                  child: Stack(
                    children: [
                      Padding(
                        padding: const EdgeInsets.all(16.0),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Row(
                              mainAxisAlignment: MainAxisAlignment.spaceBetween,
                              children: [
                                Chip(
                                  label: Text(unit.zoneId),
                                  backgroundColor: Colors.teal.shade50,
                                ),
                                Icon(Icons.circle, color: unit.hvacState == 'OFF' ? Colors.grey : Colors.green, size: 12),
                              ],
                            ),
                            const SizedBox(height: 8),
                            Text(unit.buildingId, style: TextStyle(color: Colors.grey[600], fontSize: 12)),
                            const Spacer(),
                            Row(
                              mainAxisAlignment: MainAxisAlignment.spaceBetween,
                              children: [
                                Column(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    const Text("Inside", style: TextStyle(fontSize: 10)),
                                    Text("${unit.temperatureIn.toStringAsFixed(1)}°C", style: const TextStyle(fontSize: 20, fontWeight: FontWeight.bold)),
                                  ],
                                ),
                                Column(
                                  crossAxisAlignment: CrossAxisAlignment.end,
                                  children: [
                                    const Text("Target", style: TextStyle(fontSize: 10)),
                                    Text("${unit.setPointC.toStringAsFixed(0)}°C", style: const TextStyle(fontSize: 20, fontWeight: FontWeight.bold)),
                                  ],
                                )
                              ],
                            ),
                          ],
                        ),
                      ),
                      if (unit.doorOpen)
                        Positioned(
                          top: 0, right: 0,
                          child: Container(
                            padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
                            color: Colors.red,
                            child: const Text("DOOR OPEN", style: TextStyle(color: Colors.white, fontSize: 10, fontWeight: FontWeight.bold)),
                          ),
                        )
                    ],
                  ),
                ),
              );
            },
          );
        }
      ),
    );
  }
}