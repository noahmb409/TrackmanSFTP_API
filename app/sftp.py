import paramiko
import io
import pandas as pd
from typing import Optional
from app.config import settings


def get_sftp_client() -> tuple[paramiko.SSHClient, paramiko.SFTPClient]:
    """
    Establish an SFTP connection to the Trackman server.
    Returns the SSH and SFTP client objects.
    """
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    ssh.connect(
        hostname=settings.TRACKMAN_HOST,
        port=settings.TRACKMAN_PORT,
        username=settings.TRACKMAN_USER,
        password=settings.TRACKMAN_PASSWORD,
    )

    sftp = ssh.open_sftp()
    return ssh, sftp


def list_remote_files(remote_dir: str) -> list[str]:
    """
    List all files in a remote directory on the Trackman server.
    """
    ssh, sftp = get_sftp_client()
    try:
        files = sftp.listdir(remote_dir)
        return files
    finally:
        sftp.close()
        ssh.close()


def load_csv_into_memory(remote_path: str) -> pd.DataFrame:
    """
    Download a CSV file from the Trackman SFTP server directly into memory
    (no local disk write). Returns a pandas DataFrame.
    """
    ssh, sftp = get_sftp_client()
    try:
        buffer = io.BytesIO()
        sftp.getfo(remote_path, buffer)
        buffer.seek(0)
        df = pd.read_csv(buffer)
        return df
    finally:
        sftp.close()
        ssh.close()


def load_all_csvs_from_dir(remote_dir: str) -> pd.DataFrame:
    """
    Load and concatenate all CSV files in a remote directory into a single DataFrame.
    Useful for loading a full day/season of Trackman data.
    """
    ssh, sftp = get_sftp_client()
    try:
        files = sftp.listdir(remote_dir)
        csv_files = [f for f in files if f.endswith(".csv")]

        dfs = []
        for filename in csv_files:
            remote_path = f"{remote_dir}/{filename}"
            buffer = io.BytesIO()
            sftp.getfo(remote_path, buffer)
            buffer.seek(0)
            df = pd.read_csv(buffer)
            df["_source_file"] = filename  # track origin
            dfs.append(df)

        if not dfs:
            return pd.DataFrame()

        return pd.concat(dfs, ignore_index=True)
    finally:
        sftp.close()
        ssh.close()
