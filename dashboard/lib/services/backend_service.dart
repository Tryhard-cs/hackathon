import 'dart:async';
import 'package:supabase_flutter/supabase_flutter.dart';
import '../models/hvac_history.dart';
import '../models/hvac_unit.dart';

class BackendService {
  // Singleton
  static final BackendService _instance = BackendService._internal();
  factory BackendService() => _instance;
  BackendService._internal();

  final _supabase = Supabase.instance.client;

  // Stream to simulate realtime updates from Supabase
  Stream<List<HvacUnit>> getUnitsStream() {
    return _supabase
        .from('hvac_units')
        .stream(primaryKey: ['id'])
        .map((data) => data.map((json) => HvacUnit.fromJson(json)).toList());
  }

  Future<List<HvacHistory>> getHistory(String unitId) async {
    final response = await _supabase
        .from('hvac_history')
        .select()
        .eq('unit_id', unitId)
        .order('timestamp', ascending: false) // Newest first
        .limit(24); // Last 24 logged points

    return (response as List).map((e) => HvacHistory.fromJson(e)).toList();
  }

  Future<void> updateSettings(String id, {double? setpoint, ControlMode? mode, String? state}) async {
    final updates = <String, dynamic>{};

    if (setpoint != null) updates['hvac_setpoint_c'] = setpoint;
    if (mode != null) {
      updates['control_mode'] = mode == ControlMode.manual ? 'manual' : 'optimised';
    }
    if (state != null) updates['hvac_mode'] = state;

    if (updates.isNotEmpty) {
      await _supabase.from('hvac_units').update(updates).eq('id', id);
    }
  }
}