package com.transplant.service;

import com.transplant.dto.PatientDto;
import com.transplant.entity.Patient;
import com.transplant.repository.PatientRepository;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.cache.annotation.CacheEvict;
import org.springframework.cache.annotation.Cacheable;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDate;
import java.util.List;
import java.util.Optional;

/**
 * 患者サービス
 * 
 * COBOLのPROCEDURE DIVISIONに対応するビジネスロジック
 * 
 * @author Transplant Development Team
 */
@Service
@Transactional
public class PatientService {

    @Autowired
    private PatientRepository patientRepository;

    /**
     * 患者登録
     * 
     * @param patientDto 患者DTO
     * @return 登録された患者
     */
    @CacheEvict(value = "patients", allEntries = true)
    public Patient registerPatient(PatientDto patientDto) {
        // 患者IDの重複チェック
        if (patientRepository.existsByPatientId(patientDto.getPatientId())) {
            throw new IllegalArgumentException("患者ID " + patientDto.getPatientId() + " は既に存在します");
        }

        // 登録日が設定されていない場合は現在日を設定
        if (patientDto.getRegistrationDate() == null) {
            patientDto.setRegistrationDate(LocalDate.now());
        }

        // ステータスが設定されていない場合はACTIVEを設定
        if (patientDto.getStatus() == null) {
            patientDto.setStatus("ACTIVE");
        }

        Patient patient = new Patient(
                patientDto.getPatientId(),
                patientDto.getPatientName(),
                patientDto.getPatientAge(),
                patientDto.getPatientGender(),
                patientDto.getBloodType(),
                patientDto.getOrganNeeded(),
                patientDto.getPriorityLevel(),
                patientDto.getRegistrationDate(),
                patientDto.getStatus());

        return patientRepository.save(patient);
    }

    /**
     * 患者検索（ID）
     * 
     * @param patientId 患者ID
     * @return 患者オプション
     */
    @Cacheable(value = "patients", key = "#patientId")
    public Optional<Patient> findPatientById(String patientId) {
        return patientRepository.findByPatientId(patientId);
    }

    /**
     * 患者検索（名前）
     * 
     * @param patientName 患者名
     * @return 患者リスト
     */
    @Cacheable(value = "patients", key = "'name_' + #patientName")
    public List<Patient> findPatientsByName(String patientName) {
        return patientRepository.findByPatientNameContainingIgnoreCase(patientName);
    }

    /**
     * 患者検索（血液型）
     * 
     * @param bloodType 血液型
     * @return 患者リスト
     */
    @Cacheable(value = "patients", key = "'blood_' + #bloodType")
    public List<Patient> findPatientsByBloodType(String bloodType) {
        return patientRepository.findByBloodType(bloodType);
    }

    /**
     * 患者検索（必要な臓器）
     * 
     * @param organNeeded 必要な臓器
     * @return 患者リスト
     */
    @Cacheable(value = "patients", key = "'organ_' + #organNeeded")
    public List<Patient> findPatientsByOrganNeeded(String organNeeded) {
        return patientRepository.findByOrganNeeded(organNeeded);
    }

    /**
     * 患者検索（優先度）
     * 
     * @param priorityLevel 優先度
     * @return 患者リスト
     */
    @Cacheable(value = "patients", key = "'priority_' + #priorityLevel")
    public List<Patient> findPatientsByPriorityLevel(Integer priorityLevel) {
        return patientRepository.findByPriorityLevel(priorityLevel);
    }

    /**
     * 患者検索（ステータス）
     * 
     * @param status ステータス
     * @return 患者リスト
     */
    @Cacheable(value = "patients", key = "'status_' + #status")
    public List<Patient> findPatientsByStatus(String status) {
        return patientRepository.findByStatus(status);
    }

    /**
     * 患者検索（登録日範囲）
     * 
     * @param startDate 開始日
     * @param endDate   終了日
     * @return 患者リスト
     */
    @Cacheable(value = "patients", key = "'date_' + #startDate + '_' + #endDate")
    public List<Patient> findPatientsByRegistrationDateRange(LocalDate startDate, LocalDate endDate) {
        return patientRepository.findByRegistrationDateBetween(startDate, endDate);
    }

    /**
     * 患者検索（年齢範囲）
     * 
     * @param minAge 最小年齢
     * @param maxAge 最大年齢
     * @return 患者リスト
     */
    @Cacheable(value = "patients", key = "'age_' + #minAge + '_' + #maxAge")
    public List<Patient> findPatientsByAgeRange(Integer minAge, Integer maxAge) {
        return patientRepository.findByPatientAgeBetween(minAge, maxAge);
    }

    /**
     * 患者検索（性別）
     * 
     * @param gender 性別
     * @return 患者リスト
     */
    @Cacheable(value = "patients", key = "'gender_' + #gender")
    public List<Patient> findPatientsByGender(String gender) {
        return patientRepository.findByPatientGender(gender);
    }

    /**
     * 高優先度患者の検索
     * 
     * @param minPriority 最小優先度
     * @return 患者リスト
     */
    @Cacheable(value = "patients", key = "'highPriority_' + #minPriority")
    public List<Patient> findHighPriorityPatients(Integer minPriority) {
        return patientRepository.findHighPriorityPatients(minPriority);
    }

    /**
     * アクティブな患者の検索
     * 
     * @return 患者リスト
     */
    @Cacheable(value = "patients", key = "'active'")
    public List<Patient> findActivePatients() {
        return patientRepository.findActivePatients();
    }

    /**
     * 患者情報更新
     * 
     * @param patientId  患者ID
     * @param patientDto 患者DTO
     * @return 更新された患者
     */
    @CacheEvict(value = "patients", allEntries = true)
    public Patient updatePatient(String patientId, PatientDto patientDto) {
        Optional<Patient> existingPatient = patientRepository.findByPatientId(patientId);
        if (existingPatient.isEmpty()) {
            throw new IllegalArgumentException("患者ID " + patientId + " が見つかりません");
        }

        Patient patient = existingPatient.get();
        patient.setPatientName(patientDto.getPatientName());
        patient.setPatientAge(patientDto.getPatientAge());
        patient.setPatientGender(patientDto.getPatientGender());
        patient.setBloodType(patientDto.getBloodType());
        patient.setOrganNeeded(patientDto.getOrganNeeded());
        patient.setPriorityLevel(patientDto.getPriorityLevel());
        patient.setStatus(patientDto.getStatus());

        return patientRepository.save(patient);
    }

    /**
     * 患者削除
     * 
     * @param patientId 患者ID
     */
    @CacheEvict(value = "patients", allEntries = true)
    public void deletePatient(String patientId) {
        if (!patientRepository.existsByPatientId(patientId)) {
            throw new IllegalArgumentException("患者ID " + patientId + " が見つかりません");
        }
        patientRepository.deleteById(patientId);
    }

    /**
     * 患者ステータス更新
     * 
     * @param patientId 患者ID
     * @param status    新しいステータス
     * @return 更新された患者
     */
    @CacheEvict(value = "patients", allEntries = true)
    public Patient updatePatientStatus(String patientId, String status) {
        Optional<Patient> existingPatient = patientRepository.findByPatientId(patientId);
        if (existingPatient.isEmpty()) {
            throw new IllegalArgumentException("患者ID " + patientId + " が見つかりません");
        }

        Patient patient = existingPatient.get();
        patient.setStatus(status);
        return patientRepository.save(patient);
    }

    /**
     * 患者優先度更新
     * 
     * @param patientId     患者ID
     * @param priorityLevel 新しい優先度
     * @return 更新された患者
     */
    @CacheEvict(value = "patients", allEntries = true)
    public Patient updatePatientPriority(String patientId, Integer priorityLevel) {
        if (priorityLevel < 1 || priorityLevel > 5) {
            throw new IllegalArgumentException("優先度は1から5の範囲で指定してください");
        }

        Optional<Patient> existingPatient = patientRepository.findByPatientId(patientId);
        if (existingPatient.isEmpty()) {
            throw new IllegalArgumentException("患者ID " + patientId + " が見つかりません");
        }

        Patient patient = existingPatient.get();
        patient.setPriorityLevel(priorityLevel);
        return patientRepository.save(patient);
    }

    /**
     * 臓器タイプ別の患者数統計
     * 
     * @return 統計データ
     */
    @Cacheable(value = "statistics", key = "'patientByOrgan'")
    public List<Object[]> getPatientCountByOrganType() {
        return patientRepository.getPatientCountByOrganType();
    }

    /**
     * 血液型別の患者数統計
     * 
     * @return 統計データ
     */
    @Cacheable(value = "statistics", key = "'patientByBlood'")
    public List<Object[]> getPatientCountByBloodType() {
        return patientRepository.getPatientCountByBloodType();
    }
}