enum ControlMode { manual, optimised }

class HvacUnit {
  final String id;
  final String buildingId; // building_id
  final String zoneId; // zone_id
  double temperatureIn; // temperature_in
  double temperatureOut; // temperature_out
  double setPointC; // hvac_setpoint_c
  double humidityIn; // humidity_in
  bool doorOpen; // door_open
  bool occupancyDetected; // occupancy_detected
  ControlMode controlMode; // 'manual' or 'optimised'
  String hvacState; // 'Cooling', 'Heating', 'Fan', 'OFF' - mapped from hvac_mode
  double powerKw; // hvac_power_kw
  double energyPrice; // energy_price_dt_per_kwh

  HvacUnit({
    required this.id,
    required this.buildingId,
    required this.zoneId,
    this.temperatureIn = 24.0,
    this.temperatureOut = 30.0,
    this.setPointC = 22.0,
    this.humidityIn = 45.0,
    this.doorOpen = false,
    this.occupancyDetected = true,
    this.controlMode = ControlMode.optimised,
    this.hvacState = 'Cooling',
    this.powerKw = 1.2,
    this.energyPrice = 0.2,
  });

  // Helper to calculate estimated hourly cost
  double get hourlyCost => powerKw * energyPrice;

  factory HvacUnit.fromJson(Map<String, dynamic> json) {
    return HvacUnit(
      id: json['id'] as String,
      buildingId: json['building_id'] as String,
      zoneId: json['zone_id'] as String,
      temperatureIn: (json['temperature_in'] as num).toDouble(),
      temperatureOut: (json['temperature_out'] as num).toDouble(),
      setPointC: (json['hvac_setpoint_c'] as num).toDouble(),
      humidityIn: (json['humidity_in'] as num).toDouble(),
      doorOpen: json['door_open'] as bool,
      occupancyDetected: json['occupancy_detected'] as bool,
      controlMode: json['control_mode'] == 'manual'
          ? ControlMode.manual
          : ControlMode.optimised,
      hvacState: json['hvac_mode'] as String,
      powerKw: (json['hvac_power_kw'] as num).toDouble(),
      energyPrice: (json['energy_price_dt_per_kwh'] as num).toDouble(),
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      // Add other fields if you need to create units from the app
      // For updates, we usually just send the specific fields changing
    };
  }
}