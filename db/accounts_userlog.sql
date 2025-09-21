USE [accounts_db]
GO

/****** Object:  Table [dbo].[accounts_userlog]    Script Date: 21-09-2025 10:43:01 ******/
SET ANSI_NULLS ON
GO

SET QUOTED_IDENTIFIER ON
GO

CREATE TABLE [dbo].[accounts_userlog](
	[id] [bigint] IDENTITY(1,1) NOT NULL,
	[action_performed] [nvarchar](20) NOT NULL,
	[status] [nvarchar](20) NOT NULL,
	[created_at] [datetimeoffset](7) NULL,
	[updated_at] [datetimeoffset](7) NULL,
	[user_id] [bigint] NOT NULL,
PRIMARY KEY CLUSTERED 
(
	[id] ASC
)WITH (PAD_INDEX = OFF, STATISTICS_NORECOMPUTE = OFF, IGNORE_DUP_KEY = OFF, ALLOW_ROW_LOCKS = ON, ALLOW_PAGE_LOCKS = ON, OPTIMIZE_FOR_SEQUENTIAL_KEY = OFF) ON [PRIMARY]
) ON [PRIMARY]
GO

ALTER TABLE [dbo].[accounts_userlog]  WITH CHECK ADD  CONSTRAINT [accounts_userlog_user_id_b8668504_fk_accounts_user_id] FOREIGN KEY([user_id])
REFERENCES [dbo].[accounts_user] ([id])
GO

ALTER TABLE [dbo].[accounts_userlog] CHECK CONSTRAINT [accounts_userlog_user_id_b8668504_fk_accounts_user_id]
GO