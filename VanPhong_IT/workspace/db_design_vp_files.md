# Báo cáo kiểm tra cơ sở dữ liệu và thiết kế bảng VP_Files

## 1. Kiểm tra Môi trường & Trình điều khiển (ODBC Drivers)
- Đã xác thực trên hệ thống có các driver ODBC cho SQL Server:
  - `ODBC Driver 17 for SQL Server`
  - `SQL Server Native Client 11.0`
  - `SQL Server`

---

## 2. Thiết kế Schema & Câu lệnh SQL cho Bảng `VP_Files`

### 2.1. Script tạo bảng `VP_Files` (nếu chưa tồn tại)
```sql
USE [VanPhongIT];
GO

IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='VP_Files' and xtype='U')
CREATE TABLE [dbo].[VP_Files] (
    [Id] INT IDENTITY(1,1) PRIMARY KEY,
    [CreatedAt] DATETIME2 NOT NULL DEFAULT GETDATE(),
    [Name] NVARCHAR(255) NOT NULL,
    [Mime] VARCHAR(100) NOT NULL,
    [Size] BIGINT NOT NULL,
    [Data] VARBINARY(MAX) NOT NULL
);
GO
```

### 2.2. Chỉ mục (Indexes) đề xuất tối ưu hiệu năng
Để tăng tốc độ truy vấn, tìm kiếm theo thời gian tạo hoặc tên file:
```sql
-- Chỉ mục hỗ trợ sắp xếp và lọc theo thời gian tạo mới nhất
CREATE NONCLUSTERED INDEX [IX_VP_Files_CreatedAt] 
ON [dbo].[VP_Files] ([CreatedAt] DESC);

-- Chỉ mục tìm kiếm theo tên file
CREATE NONCLUSTERED INDEX [IX_VP_Files_Name] 
ON [dbo].[VP_Files] ([Name]);
GO
```

### 2.3. Câu lệnh SQL mẫu thao tác (CRUD)

#### Thêm mới file (Insert)
```sql
INSERT INTO [dbo].[VP_Files] ([CreatedAt], [Name], [Mime], [Size], [Data])
VALUES (GETDATE(), @Name, @Mime, @Size, @Data);
```

#### Truy vấn lấy danh sách file (phân trang / top 1000)
```sql
SELECT TOP (1000) 
    [Id], 
    [CreatedAt], 
    [Name], 
    [Mime], 
    [Size]
FROM [dbo].[VP_Files]
ORDER BY [CreatedAt] DESC;
```

#### Tải nội dung file theo Id
```sql
SELECT [Data], [Mime], [Name]
FROM [dbo].[VP_Files]
WHERE [Id] = @Id;
```
