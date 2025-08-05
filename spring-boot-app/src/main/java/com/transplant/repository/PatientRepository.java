package com.transplant.repository;

import com.transplant.entity.Patient;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import java.time.LocalDate;
import java.util.List;
import java.util.Optional;

/**
 * 患者リポジトリ
 * 
 * COBOLのDB2 EXEC SQL文に対応するSpring Data JPAリポジトリ
 * 
 * @author Transplant Development Team
 */
@Repository
public interface PatientRepository extends JpaRepository<Patient, String> {

    /**
     * 患者名による検索
     * 
     * @param patientName 患者名
     * @return 患者リスト
     */
    List<Patient> findByPatientNameContainingIgnoreCase(String patientName);

    /**
     * 血液型による検索
     * 
     * @param bloodType 血液型
     * @return 患者リスト
     */
    List<Patient> findByBloodType(String bloodType);

    /**
     * 必要な臓器による検索
     * 
     * @param organNeeded 必要な臓器
     * @return 患者リスト
     */
    List<Patient> findByOrganNeeded(String organNeeded);

    /**
     * 優先度による検索
     * 
     * @param priorityLevel 優先度
     * @return 患者リスト
     */
    List<Patient> findByPriorityLevel(Integer priorityLevel);

    /**
     * ステータスによる検索
     * 
     * @param status ステータス
     * @return 患者リスト
     */
    List<Patient> findByStatus(String status);

    /**
     * 登録日範囲による検索
     * 
     * @param startDate 開始日
     * @param endDate   終了日
     * @return 患者リスト
     */
    List<Patient> findByRegistrationDateBetween(LocalDate startDate, LocalDate endDate);

    /**
     * 年齢範囲による検索
     * 
     * @param minAge 最小年齢
     * @param maxAge 最大年齢
     * @return 患者リスト
     */
    List<Patient> findByPatientAgeBetween(Integer minAge, Integer maxAge);

    /**
     * 性別による検索
     * 
     * @param gender 性別 (M/F)
     * @return 患者リスト
     */
    List<Patient> findByPatientGender(String gender);

    /**
     * 複数条件による検索
     * 
     * @param bloodType   血液型
     * @param organNeeded 必要な臓器
     * @param status      ステータス
     * @return 患者リスト
     */
    @Query("SELECT p FROM Patient p WHERE p.bloodType = :bloodType " +
            "AND p.organNeeded = :organNeeded AND p.status = :status")
    List<Patient> findByBloodTypeAndOrganNeededAndStatus(
            @Param("bloodType") String bloodType,
            @Param("organNeeded") String organNeeded,
            @Param("status") String status);

    /**
     * 高優先度患者の検索
     * 
     * @param minPriority 最小優先度
     * @return 患者リスト
     */
    @Query("SELECT p FROM Patient p WHERE p.priorityLevel >= :minPriority " +
            "ORDER BY p.priorityLevel DESC, p.registrationDate ASC")
    List<Patient> findHighPriorityPatients(@Param("minPriority") Integer minPriority);

    /**
     * 患者IDの存在確認
     * 
     * @param patientId 患者ID
     * @return 存在する場合true
     */
    boolean existsByPatientId(String patientId);

    /**
     * 患者IDによる検索（Optional）
     * 
     * @param patientId 患者ID
     * @return 患者オプション
     */
    Optional<Patient> findByPatientId(String patientId);

    /**
     * アクティブな患者の検索
     * 
     * @return アクティブな患者リスト
     */
    @Query("SELECT p FROM Patient p WHERE p.status = 'ACTIVE' " +
            "ORDER BY p.priorityLevel DESC, p.registrationDate ASC")
    List<Patient> findActivePatients();

    /**
     * 臓器タイプ別の患者数統計
     * 
     * @return 臓器タイプ別患者数
     */
    @Query("SELECT p.organNeeded, COUNT(p) FROM Patient p " +
            "WHERE p.status = 'ACTIVE' GROUP BY p.organNeeded")
    List<Object[]> getPatientCountByOrganType();

    /**
     * 血液型別の患者数統計
     * 
     * @return 血液型別患者数
     */
    @Query("SELECT p.bloodType, COUNT(p) FROM Patient p " +
            "WHERE p.status = 'ACTIVE' GROUP BY p.bloodType")
    List<Object[]> getPatientCountByBloodType();
}