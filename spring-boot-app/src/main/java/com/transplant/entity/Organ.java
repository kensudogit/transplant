package com.transplant.entity;

import jakarta.persistence.*;
import jakarta.validation.constraints.*;
import org.springframework.data.annotation.CreatedDate;
import org.springframework.data.annotation.LastModifiedDate;
import org.springframework.data.jpa.domain.support.AuditingEntityListener;

import java.time.LocalDate;
import java.time.LocalDateTime;

/**
 * 臓器エンティティ
 * 
 * COBOLのORGAN-RECORD構造に対応するJPAエンティティ
 * 
 * @author Transplant Development Team
 */
@Entity
@Table(name = "ORGANS")
@EntityListeners(AuditingEntityListener.class)
public class Organ {

    @Id
    @Column(name = "ORGAN_ID", length = 10, nullable = false)
    @NotBlank(message = "臓器IDは必須です")
    @Size(max = 10, message = "臓器IDは10文字以内で入力してください")
    private String organId;

    @Column(name = "DONOR_ID", length = 10, nullable = false)
    @NotBlank(message = "ドナーIDは必須です")
    @Size(max = 10, message = "ドナーIDは10文字以内で入力してください")
    private String donorId;

    @Column(name = "ORGAN_TYPE", length = 20, nullable = false)
    @NotBlank(message = "臓器タイプは必須です")
    @Size(max = 20, message = "臓器タイプは20文字以内で入力してください")
    private String organType;

    @Column(name = "BLOOD_TYPE", length = 3, nullable = false)
    @NotBlank(message = "血液型は必須です")
    @Pattern(regexp = "A\\+|A-|B\\+|B-|AB\\+|AB-|O\\+|O-", message = "有効な血液型を入力してください")
    private String bloodType;

    @Column(name = "TISSUE_TYPE", length = 10, nullable = false)
    @NotBlank(message = "組織タイプは必須です")
    @Size(max = 10, message = "組織タイプは10文字以内で入力してください")
    private String tissueType;

    @Column(name = "DONATION_DATE", nullable = false)
    @NotNull(message = "提供日は必須です")
    private LocalDate donationDate;

    @Column(name = "EXPIRY_DATE", nullable = false)
    @NotNull(message = "有効期限は必須です")
    private LocalDate expiryDate;

    @Column(name = "STATUS", length = 10, nullable = false)
    @NotBlank(message = "ステータスは必須です")
    @Size(max = 10, message = "ステータスは10文字以内で入力してください")
    private String status;

    @Column(name = "LOCATION", length = 50, nullable = false)
    @NotBlank(message = "保管場所は必須です")
    @Size(max = 50, message = "保管場所は50文字以内で入力してください")
    private String location;

    @Column(name = "MATCH_SCORE", nullable = false)
    @NotNull(message = "適合スコアは必須です")
    @Min(value = 0, message = "適合スコアは0以上で入力してください")
    @Max(value = 100, message = "適合スコアは100以下で入力してください")
    private Integer matchScore;

    @CreatedDate
    @Column(name = "CREATED_AT", nullable = false, updatable = false)
    private LocalDateTime createdAt;

    @LastModifiedDate
    @Column(name = "UPDATED_AT", nullable = false)
    private LocalDateTime updatedAt;

    /**
     * デフォルトコンストラクタ
     * JPAエンティティの要件
     */
    public Organ() {
    }

    /**
     * 全引数コンストラクタ
     * 
     * @param organId      臓器ID
     * @param donorId      ドナーID
     * @param organType    臓器タイプ
     * @param bloodType    血液型
     * @param tissueType   組織タイプ
     * @param donationDate 提供日
     * @param expiryDate   有効期限
     * @param status       ステータス
     * @param location     保管場所
     * @param matchScore   適合スコア
     */
    public Organ(String organId, String donorId, String organType, String bloodType,
            String tissueType, LocalDate donationDate, LocalDate expiryDate,
            String status, String location, Integer matchScore) {
        this.organId = organId;
        this.donorId = donorId;
        this.organType = organType;
        this.bloodType = bloodType;
        this.tissueType = tissueType;
        this.donationDate = donationDate;
        this.expiryDate = expiryDate;
        this.status = status;
        this.location = location;
        this.matchScore = matchScore;
    }

    // Getter and Setter methods
    public String getOrganId() {
        return organId;
    }

    public void setOrganId(String organId) {
        this.organId = organId;
    }

    public String getDonorId() {
        return donorId;
    }

    public void setDonorId(String donorId) {
        this.donorId = donorId;
    }

    public String getOrganType() {
        return organType;
    }

    public void setOrganType(String organType) {
        this.organType = organType;
    }

    public String getBloodType() {
        return bloodType;
    }

    public void setBloodType(String bloodType) {
        this.bloodType = bloodType;
    }

    public String getTissueType() {
        return tissueType;
    }

    public void setTissueType(String tissueType) {
        this.tissueType = tissueType;
    }

    public LocalDate getDonationDate() {
        return donationDate;
    }

    public void setDonationDate(LocalDate donationDate) {
        this.donationDate = donationDate;
    }

    public LocalDate getExpiryDate() {
        return expiryDate;
    }

    public void setExpiryDate(LocalDate expiryDate) {
        this.expiryDate = expiryDate;
    }

    public String getStatus() {
        return status;
    }

    public void setStatus(String status) {
        this.status = status;
    }

    public String getLocation() {
        return location;
    }

    public void setLocation(String location) {
        this.location = location;
    }

    public Integer getMatchScore() {
        return matchScore;
    }

    public void setMatchScore(Integer matchScore) {
        this.matchScore = matchScore;
    }

    public LocalDateTime getCreatedAt() {
        return createdAt;
    }

    public void setCreatedAt(LocalDateTime createdAt) {
        this.createdAt = createdAt;
    }

    public LocalDateTime getUpdatedAt() {
        return updatedAt;
    }

    public void setUpdatedAt(LocalDateTime updatedAt) {
        this.updatedAt = updatedAt;
    }

    @Override
    public String toString() {
        return "Organ{" +
                "organId='" + organId + '\'' +
                ", donorId='" + donorId + '\'' +
                ", organType='" + organType + '\'' +
                ", bloodType='" + bloodType + '\'' +
                ", tissueType='" + tissueType + '\'' +
                ", donationDate=" + donationDate +
                ", expiryDate=" + expiryDate +
                ", status='" + status + '\'' +
                ", location='" + location + '\'' +
                ", matchScore=" + matchScore +
                ", createdAt=" + createdAt +
                ", updatedAt=" + updatedAt +
                '}';
    }

    @Override
    public boolean equals(Object o) {
        if (this == o)
            return true;
        if (o == null || getClass() != o.getClass())
            return false;
        Organ organ = (Organ) o;
        return organId != null ? organId.equals(organ.organId) : organ.organId == null;
    }

    @Override
    public int hashCode() {
        return organId != null ? organId.hashCode() : 0;
    }
}