package com.transplant.repository;

import com.transplant.entity.Organ;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import java.time.LocalDate;
import java.util.List;
import java.util.Optional;

/**
 * 臓器リポジトリ
 * 
 * COBOLのDB2 EXEC SQL文に対応するSpring Data JPAリポジトリ
 * 
 * @author Transplant Development Team
 */
@Repository
public interface OrganRepository extends JpaRepository<Organ, String> {

    /**
     * 臓器タイプによる検索
     * 
     * @param organType 臓器タイプ
     * @return 臓器リスト
     */
    List<Organ> findByOrganType(String organType);

    /**
     * 血液型による検索
     * 
     * @param bloodType 血液型
     * @return 臓器リスト
     */
    List<Organ> findByBloodType(String bloodType);

    /**
     * 組織タイプによる検索
     * 
     * @param tissueType 組織タイプ
     * @return 臓器リスト
     */
    List<Organ> findByTissueType(String tissueType);

    /**
     * ステータスによる検索
     * 
     * @param status ステータス
     * @return 臓器リスト
     */
    List<Organ> findByStatus(String status);

    /**
     * 保管場所による検索
     * 
     * @param location 保管場所
     * @return 臓器リスト
     */
    List<Organ> findByLocation(String location);

    /**
     * ドナーIDによる検索
     * 
     * @param donorId ドナーID
     * @return 臓器リスト
     */
    List<Organ> findByDonorId(String donorId);

    /**
     * 提供日範囲による検索
     * 
     * @param startDate 開始日
     * @param endDate   終了日
     * @return 臓器リスト
     */
    List<Organ> findByDonationDateBetween(LocalDate startDate, LocalDate endDate);

    /**
     * 有効期限による検索（有効期限内）
     * 
     * @param currentDate 現在日
     * @return 有効期限内の臓器リスト
     */
    @Query("SELECT o FROM Organ o WHERE o.expiryDate >= :currentDate " +
            "AND o.status = 'AVAILABLE' ORDER BY o.expiryDate ASC")
    List<Organ> findAvailableOrgansByExpiryDate(@Param("currentDate") LocalDate currentDate);

    /**
     * 適合スコアによる検索
     * 
     * @param minScore 最小スコア
     * @return 臓器リスト
     */
    List<Organ> findByMatchScoreGreaterThanEqual(Integer minScore);

    /**
     * 複数条件による検索
     * 
     * @param organType 臓器タイプ
     * @param bloodType 血液型
     * @param status    ステータス
     * @return 臓器リスト
     */
    @Query("SELECT o FROM Organ o WHERE o.organType = :organType " +
            "AND o.bloodType = :bloodType AND o.status = :status")
    List<Organ> findByOrganTypeAndBloodTypeAndStatus(
            @Param("organType") String organType,
            @Param("bloodType") String bloodType,
            @Param("status") String status);

    /**
     * 利用可能な臓器の検索
     * 
     * @return 利用可能な臓器リスト
     */
    @Query("SELECT o FROM Organ o WHERE o.status = 'AVAILABLE' " +
            "AND o.expiryDate >= CURRENT_DATE ORDER BY o.expiryDate ASC")
    List<Organ> findAvailableOrgans();

    /**
     * 臓器IDの存在確認
     * 
     * @param organId 臓器ID
     * @return 存在する場合true
     */
    boolean existsByOrganId(String organId);

    /**
     * 臓器IDによる検索（Optional）
     * 
     * @param organId 臓器ID
     * @return 臓器オプション
     */
    Optional<Organ> findByOrganId(String organId);

    /**
     * 期限切れ臓器の検索
     * 
     * @return 期限切れ臓器リスト
     */
    @Query("SELECT o FROM Organ o WHERE o.expiryDate < CURRENT_DATE " +
            "AND o.status = 'AVAILABLE'")
    List<Organ> findExpiredOrgans();

    /**
     * 高適合スコア臓器の検索
     * 
     * @param minScore 最小スコア
     * @return 高適合スコア臓器リスト
     */
    @Query("SELECT o FROM Organ o WHERE o.matchScore >= :minScore " +
            "AND o.status = 'AVAILABLE' ORDER BY o.matchScore DESC")
    List<Organ> findHighMatchScoreOrgans(@Param("minScore") Integer minScore);

    /**
     * 臓器タイプ別の統計
     * 
     * @return 臓器タイプ別統計
     */
    @Query("SELECT o.organType, COUNT(o), " +
            "SUM(CASE WHEN o.status = 'AVAILABLE' THEN 1 ELSE 0 END) " +
            "FROM Organ o GROUP BY o.organType")
    List<Object[]> getOrganStatisticsByType();

    /**
     * 血液型別の統計
     * 
     * @return 血液型別統計
     */
    @Query("SELECT o.bloodType, COUNT(o), " +
            "SUM(CASE WHEN o.status = 'AVAILABLE' THEN 1 ELSE 0 END) " +
            "FROM Organ o GROUP BY o.bloodType")
    List<Object[]> getOrganStatisticsByBloodType();

    /**
     * 保管場所別の統計
     * 
     * @return 保管場所別統計
     */
    @Query("SELECT o.location, COUNT(o), " +
            "SUM(CASE WHEN o.status = 'AVAILABLE' THEN 1 ELSE 0 END) " +
            "FROM Organ o GROUP BY o.location")
    List<Object[]> getOrganStatisticsByLocation();
}