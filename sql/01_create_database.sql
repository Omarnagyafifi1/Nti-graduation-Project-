USE [master];
GO
IF DB_ID(N'ImpactGraph_Source') IS NULL EXEC(N'CREATE DATABASE [ImpactGraph_Source]');
GO
IF DB_ID(N'ImpactGraph_Staging') IS NULL EXEC(N'CREATE DATABASE [ImpactGraph_Staging]');
GO
