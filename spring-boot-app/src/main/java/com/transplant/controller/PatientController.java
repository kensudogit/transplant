package com.transplant.controller;

import com.transplant.dto.PatientDto;
import com.transplant.entity.Patient;
import com.transplant.service.PatientService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.Parameter;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDate;
import java.util.List;
import java.util.Optional;

/**
 * 患者管理コントローラー
 * 
 * COBOLの画面制御に対応するRESTful API
 * 
 * @author Transplant Development Team
 */
@RestController
@RequestMapping("/api/patients")
@Tag(name = "患者管理", description = "患者情報の管理API")
public class PatientController {

    @Autowired
    private PatientService patientService;

    /**
     * 患者登録
     * 
     * @param patientDto 患者DTO
     * @return 登録された患者
     */
    @PostMapping
    @Operation(summary = "患者登録", description = "新しい患者を登録します")
    public ResponseEntity<Patient> registerPatient(
            @Parameter(description = "患者情報") @Valid @RequestBody PatientDto patientDto) {
        try {
            Patient patient = patientService.registerPatient(patientDto);
            return ResponseEntity.status(HttpStatus.CREATED).body(patient);
        } catch (IllegalArgumentException e) {
            return ResponseEntity.badRequest().build();
        }
    }

    /**
     * 患者検索（ID）
     * 
     * @param patientId 患者ID
     * @return 患者情報
     */
    @GetMapping("/{patientId}")
    @Operation(summary = "患者検索（ID）", description = "患者IDで患者を検索します")
    public ResponseEntity<Patient> getPatientById(
            @Parameter(description = "患者ID") @PathVariable String patientId) {
        Optional<Patient> patient = patientService.findPatientById(patientId);
        return patient.map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }

    /**
     * 患者検索（名前）
     * 
     * @param patientName 患者名
     * @return 患者リスト
     */
    @GetMapping("/search/name")
    @Operation(summary = "患者検索（名前）", description = "患者名で患者を検索します")
    public ResponseEntity<List<Patient>> getPatientsByName(
            @Parameter(description = "患者名") @RequestParam String patientName) {
        List<Patient> patients = patientService.findPatientsByName(patientName);
        return ResponseEntity.ok(patients);
    }

    /**
     * 患者検索（血液型）
     * 
     * @param bloodType 血液型
     * @return 患者リスト
     */
    @GetMapping("/search/blood-type")
    @Operation(summary = "患者検索（血液型）", description = "血液型で患者を検索します")
    public ResponseEntity<List<Patient>> getPatientsByBloodType(
            @Parameter(description = "血液型") @RequestParam String bloodType) {
        List<Patient> patients = patientService.findPatientsByBloodType(bloodType);
        return ResponseEntity.ok(patients);
    }

    /**
     * 患者検索（必要な臓器）
     * 
     * @param organNeeded 必要な臓器
     * @return 患者リスト
     */
    @GetMapping("/search/organ-needed")
    @Operation(summary = "患者検索（必要な臓器）", description = "必要な臓器で患者を検索します")
    public ResponseEntity<List<Patient>> getPatientsByOrganNeeded(
            @Parameter(description = "必要な臓器") @RequestParam String organNeeded) {
        List<Patient> patients = patientService.findPatientsByOrganNeeded(organNeeded);
        return ResponseEntity.ok(patients);
    }

    /**
     * 患者検索（優先度）
     * 
     * @param priorityLevel 優先度
     * @return 患者リスト
     */
    @GetMapping("/search/priority")
    @Operation(summary = "患者検索（優先度）", description = "優先度で患者を検索します")
    public ResponseEntity<List<Patient>> getPatientsByPriorityLevel(
            @Parameter(description = "優先度") @RequestParam Integer priorityLevel) {
        List<Patient> patients = patientService.findPatientsByPriorityLevel(priorityLevel);
        return ResponseEntity.ok(patients);
    }

    /**
     * 患者検索（ステータス）
     * 
     * @param status ステータス
     * @return 患者リスト
     */
    @GetMapping("/search/status")
    @Operation(summary = "患者検索（ステータス）", description = "ステータスで患者を検索します")
    public ResponseEntity<List<Patient>> getPatientsByStatus(
            @Parameter(description = "ステータス") @RequestParam String status) {
        List<Patient> patients = patientService.findPatientsByStatus(status);
        return ResponseEntity.ok(patients);
    }

    /**
     * 患者検索（登録日範囲）
     * 
     * @param startDate 開始日
     * @param endDate   終了日
     * @return 患者リスト
     */
    @GetMapping("/search/registration-date")
    @Operation(summary = "患者検索（登録日範囲）", description = "登録日範囲で患者を検索します")
    public ResponseEntity<List<Patient>> getPatientsByRegistrationDateRange(
            @Parameter(description = "開始日") @RequestParam @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate startDate,
            @Parameter(description = "終了日") @RequestParam @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate endDate) {
        List<Patient> patients = patientService.findPatientsByRegistrationDateRange(startDate, endDate);
        return ResponseEntity.ok(patients);
    }

    /**
     * 患者検索（年齢範囲）
     * 
     * @param minAge 最小年齢
     * @param maxAge 最大年齢
     * @return 患者リスト
     */
    @GetMapping("/search/age-range")
    @Operation(summary = "患者検索（年齢範囲）", description = "年齢範囲で患者を検索します")
    public ResponseEntity<List<Patient>> getPatientsByAgeRange(
            @Parameter(description = "最小年齢") @RequestParam Integer minAge,
            @Parameter(description = "最大年齢") @RequestParam Integer maxAge) {
        List<Patient> patients = patientService.findPatientsByAgeRange(minAge, maxAge);
        return ResponseEntity.ok(patients);
    }

    /**
     * 患者検索（性別）
     * 
     * @param gender 性別
     * @return 患者リスト
     */
    @GetMapping("/search/gender")
    @Operation(summary = "患者検索（性別）", description = "性別で患者を検索します")
    public ResponseEntity<List<Patient>> getPatientsByGender(
            @Parameter(description = "性別") @RequestParam String gender) {
        List<Patient> patients = patientService.findPatientsByGender(gender);
        return ResponseEntity.ok(patients);
    }

    /**
     * 高優先度患者の検索
     * 
     * @param minPriority 最小優先度
     * @return 患者リスト
     */
    @GetMapping("/search/high-priority")
    @Operation(summary = "高優先度患者検索", description = "指定された優先度以上の患者を検索します")
    public ResponseEntity<List<Patient>> getHighPriorityPatients(
            @Parameter(description = "最小優先度") @RequestParam(defaultValue = "4") Integer minPriority) {
        List<Patient> patients = patientService.findHighPriorityPatients(minPriority);
        return ResponseEntity.ok(patients);
    }

    /**
     * アクティブな患者の検索
     * 
     * @return 患者リスト
     */
    @GetMapping("/active")
    @Operation(summary = "アクティブ患者一覧", description = "アクティブな患者の一覧を取得します")
    public ResponseEntity<List<Patient>> getActivePatients() {
        List<Patient> patients = patientService.findActivePatients();
        return ResponseEntity.ok(patients);
    }

    /**
     * 患者情報更新
     * 
     * @param patientId  患者ID
     * @param patientDto 患者DTO
     * @return 更新された患者
     */
    @PutMapping("/{patientId}")
    @Operation(summary = "患者情報更新", description = "患者情報を更新します")
    public ResponseEntity<Patient> updatePatient(
            @Parameter(description = "患者ID") @PathVariable String patientId,
            @Parameter(description = "患者情報") @Valid @RequestBody PatientDto patientDto) {
        try {
            Patient patient = patientService.updatePatient(patientId, patientDto);
            return ResponseEntity.ok(patient);
        } catch (IllegalArgumentException e) {
            return ResponseEntity.notFound().build();
        }
    }

    /**
     * 患者削除
     * 
     * @param patientId 患者ID
     * @return 削除結果
     */
    @DeleteMapping("/{patientId}")
    @Operation(summary = "患者削除", description = "患者を削除します")
    public ResponseEntity<Void> deletePatient(
            @Parameter(description = "患者ID") @PathVariable String patientId) {
        try {
            patientService.deletePatient(patientId);
            return ResponseEntity.noContent().build();
        } catch (IllegalArgumentException e) {
            return ResponseEntity.notFound().build();
        }
    }

    /**
     * 患者ステータス更新
     * 
     * @param patientId 患者ID
     * @param status    新しいステータス
     * @return 更新された患者
     */
    @PatchMapping("/{patientId}/status")
    @Operation(summary = "患者ステータス更新", description = "患者のステータスを更新します")
    public ResponseEntity<Patient> updatePatientStatus(
            @Parameter(description = "患者ID") @PathVariable String patientId,
            @Parameter(description = "新しいステータス") @RequestParam String status) {
        try {
            Patient patient = patientService.updatePatientStatus(patientId, status);
            return ResponseEntity.ok(patient);
        } catch (IllegalArgumentException e) {
            return ResponseEntity.notFound().build();
        }
    }

    /**
     * 患者優先度更新
     * 
     * @param patientId     患者ID
     * @param priorityLevel 新しい優先度
     * @return 更新された患者
     */
    @PatchMapping("/{patientId}/priority")
    @Operation(summary = "患者優先度更新", description = "患者の優先度を更新します")
    public ResponseEntity<Patient> updatePatientPriority(
            @Parameter(description = "患者ID") @PathVariable String patientId,
            @Parameter(description = "新しい優先度") @RequestParam Integer priorityLevel) {
        try {
            Patient patient = patientService.updatePatientPriority(patientId, priorityLevel);
            return ResponseEntity.ok(patient);
        } catch (IllegalArgumentException e) {
            return ResponseEntity.badRequest().build();
        }
    }

    /**
     * 臓器タイプ別の患者数統計
     * 
     * @return 統計データ
     */
    @GetMapping("/statistics/by-organ-type")
    @Operation(summary = "臓器タイプ別統計", description = "臓器タイプ別の患者数統計を取得します")
    public ResponseEntity<List<Object[]>> getPatientCountByOrganType() {
        List<Object[]> statistics = patientService.getPatientCountByOrganType();
        return ResponseEntity.ok(statistics);
    }

    /**
     * 血液型別の患者数統計
     * 
     * @return 統計データ
     */
    @GetMapping("/statistics/by-blood-type")
    @Operation(summary = "血液型別統計", description = "血液型別の患者数統計を取得します")
    public ResponseEntity<List<Object[]>> getPatientCountByBloodType() {
        List<Object[]> statistics = patientService.getPatientCountByBloodType();
        return ResponseEntity.ok(statistics);
    }
}