import 'package:flutter/material.dart';
import 'dart:math';
import '../models/hvac_unit.dart';
import '../models/hvac_history.dart';
import '../services/backend_service.dart';

class UnitDetailPage extends StatefulWidget {
  final String unitId;
  const UnitDetailPage({super.key, required this.unitId});

  @override
  State<UnitDetailPage> createState() => _UnitDetailPageState();
}

class _UnitDetailPageState extends State<UnitDetailPage> {
  // Local state for optimistic UI updates
  late HvacUnit _unit;

  @override
  Widget build(BuildContext context) {
    return StreamBuilder<List<HvacUnit>>(
      stream: BackendService().getUnitsStream(),
      builder: (context, snapshot) {
        if (!snapshot.hasData) return const Scaffold(body: Center(child: CircularProgressIndicator()));
        
        // Find our unit
        try {
          _unit = snapshot.data!.firstWhere((u) => u.id == widget.unitId);
        } catch (e) {
          return const Scaffold(body: Center(child: Text("Unit not found")));
        }

        final isManual = _unit.controlMode == ControlMode.manual;

        return Scaffold(
          appBar: AppBar(
            title: Text("${_unit.buildingId} - ${_unit.zoneId}"),
          ),
          body: SingleChildScrollView(
            padding: const EdgeInsets.all(24),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                // Status Header
                Row(
                  children: [
                    Container(
                      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                      decoration: BoxDecoration(
                        color: isManual ? Colors.amber.shade100 : Colors.purple.shade100,
                        borderRadius: BorderRadius.circular(16),
                      ),
                      child: Text(isManual ? "MANUAL OVERRIDE" : "AI OPTIMIZED", 
                        style: TextStyle(color: isManual ? Colors.amber[900] : Colors.purple[900], fontWeight: FontWeight.bold)
                      ),
                    ),
                    const Spacer(),
                    if (_unit.doorOpen)
                      const Chip(avatar: Icon(Icons.warning, color: Colors.white, size: 16), label: Text("DOOR OPEN", style: TextStyle(color: Colors.white)), backgroundColor: Colors.red),
                  ],
                ),
                const SizedBox(height: 24),

                // Controls Section
                Card(
                  child: Padding(
                    padding: const EdgeInsets.all(24),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        const Text("Controls", style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
                        const SizedBox(height: 16),
                        Row(
                          mainAxisAlignment: MainAxisAlignment.spaceBetween,
                          children: [
                            const Text("Optimization Mode"),
                            Switch(
                              value: _unit.controlMode == ControlMode.optimised,
                              onChanged: (val) {
                                BackendService().updateSettings(_unit.id, mode: val ? ControlMode.optimised : ControlMode.manual);
                              },
                              activeColor: Colors.purple,
                            ),
                          ],
                        ),
                        const Divider(),
                        const SizedBox(height: 16),
                        Row(
                          children: [
                            const Text("Setpoint"),
                            Expanded(
                              child: Slider(
                                value: _unit.setPointC,
                                min: 16,
                                max: 30,
                                divisions: 14,
                                label: "${_unit.setPointC}°C",
                                onChanged: isManual ? (val) {
                                  BackendService().updateSettings(_unit.id, setpoint: val);
                                } : null, // Disable slider if in Optimized mode
                              ),
                            ),
                            Text("${_unit.setPointC.toStringAsFixed(0)}°C", style: const TextStyle(fontSize: 24, fontWeight: FontWeight.bold)),
                          ],
                        ),
                        if (!isManual)
                          const Padding(
                            padding: EdgeInsets.only(top: 8.0),
                            child: Text("⚠ Switch to Manual mode to adjust temperature.", style: TextStyle(color: Colors.grey, fontStyle: FontStyle.italic)),
                          ),
                        const SizedBox(height: 16),
                        Center(
                          child: SegmentedButton<String>(
                            segments: const [
                              ButtonSegment(value: 'OFF', label: Text('OFF'), icon: Icon(Icons.power_settings_new)),
                              ButtonSegment(value: 'Cooling', label: Text('Cooling'), icon: Icon(Icons.ac_unit)),
                              ButtonSegment(value: 'Heating', label: Text('Heating'), icon: Icon(Icons.local_fire_department)),
                            ],
                            selected: {_unit.hvacState},
                            onSelectionChanged: isManual ? (Set<String> newSelection) {
                              BackendService().updateSettings(_unit.id, state: newSelection.first);
                            } : null,
                          ),
                        ),
                      ],
                    ),
                  ),
                ),

                const SizedBox(height: 24),
                const Text("Usage History (Recent)", style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
                const SizedBox(height: 16),
                // Simple simulated bar chart using standard widgets (No 3rd party deps for this POC)
                SizedBox(
                  height: 200,
                  child: FutureBuilder<List<HvacHistory>>(
                    future: BackendService().getHistory(_unit.id),
                    builder: (context, snapshot) {
                      if (!snapshot.hasData) return const Center(child: CircularProgressIndicator());
                      final history = snapshot.data!;
                      if (history.isEmpty) return const Center(child: Text("No history data available"));

                      // Sort oldest to newest for the graph
                      history.sort((a, b) => a.timestamp.compareTo(b.timestamp));

                      return Padding(
                        padding: const EdgeInsets.only(top: 10, bottom: 20, right: 10),
                        child: CustomPaint(
                          size: const Size(double.infinity, 200),
                          painter: _HistoryLineChartPainter(history: history, color: Colors.teal),
                        ),
                      );
                    },
                  ),
                ),
              ],
            ),
          ),
        );
      }
    );
  }
}

class _HistoryLineChartPainter extends CustomPainter {
  final List<HvacHistory> history;
  final Color color;

  _HistoryLineChartPainter({required this.history, required this.color});

  @override
  void paint(Canvas canvas, Size size) {
    if (history.isEmpty) return;

    final linePaint = Paint()
      ..color = color
      ..strokeWidth = 3.0
      ..style = PaintingStyle.stroke
      ..strokeCap = StrokeCap.round;

    final dotPaint = Paint()
      ..color = color
      ..style = PaintingStyle.fill;

    // Calculate scale
    double maxVal = history.map((e) => e.powerKw).reduce(max);
    if (maxVal == 0) maxVal = 1;
    double topBound = maxVal * 1.2; // 20% headroom

    final double stepX = size.width / (history.length > 1 ? history.length - 1 : 1);
    final path = Path();
    final points = <Offset>[];

    for (int i = 0; i < history.length; i++) {
      final x = i * stepX;
      final y = size.height - ((history[i].powerKw / topBound) * size.height);
      points.add(Offset(x, y));

      if (i == 0) path.moveTo(x, y);
      else path.lineTo(x, y);
    }

    // Draw Gradient Fill
    final fillPath = Path.from(path)
      ..lineTo(size.width, size.height)
      ..lineTo(0, size.height)
      ..close();

    final gradient = LinearGradient(
      colors: [color.withOpacity(0.3), color.withOpacity(0.0)],
      begin: Alignment.topCenter,
      end: Alignment.bottomCenter,
    );

    canvas.drawPath(fillPath, Paint()..shader = gradient.createShader(Rect.fromLTWH(0, 0, size.width, size.height)));
    canvas.drawPath(path, linePaint);

    // Draw Dots and Labels
    for (int i = 0; i < points.length; i++) {
      canvas.drawCircle(points[i], 4, dotPaint);
      
      // Draw Labels on key points to avoid clutter
      if (i == 0 || i == points.length - 1 || i % 5 == 0) {
         // ... drawing logic omitted for brevity, simple dots are cleaner for POC
      }
    }
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => true;
}