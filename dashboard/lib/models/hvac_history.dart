class HvacHistory {
  final DateTime timestamp;
  final double powerKw;
  final double temperatureIn;

  HvacHistory({
    required this.timestamp,
    required this.powerKw,
    required this.temperatureIn,
  });

  factory HvacHistory.fromJson(Map<String, dynamic> json) {
    return HvacHistory(
      timestamp: DateTime.parse(json['timestamp']),
      powerKw: (json['power_kw'] as num).toDouble(),
      temperatureIn: (json['temperature_in'] as num).toDouble(),
    );
  }
}