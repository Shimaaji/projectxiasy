using cfg;
using System;
using Unity.Multiplayer.Center.Common.Analytics;
using UnityEngine;

public class GameObjectManager : Singleton<GameObjectManager>
{
    private PlayerObj mainPlayer;
    public PlayerObj MainPlayer => mainPlayer;
    private bool isCreatedPlayer = false;
    public void CreatePlayer(int unitId, bool is_async = true)
    {
        //如果已经创建，则不用重复创建
        if (isCreatedPlayer)
        {
            return;
        }            
        isCreatedPlayer = true;

        Unit unit = ConfigManager.Instance.Tables.TbUnit.Get(unitId);
        string path = ResUtil.PlayerModelPath + unit.Model;
        ResourceManager.Instance.LoadPrefabAsync(path, OnPrefabLoaded);
    }

    private void OnPrefabLoaded(GameObject go)
    {
        go.transform.position = Vector3.zero;
        go.transform.rotation = Quaternion.identity;
        mainPlayer = go.AddComponent<PlayerObj>();
    }

    public void RemovePlayer()
    {
        if (!isCreatedPlayer || mainPlayer == null)
        {
            return;
        }
        isCreatedPlayer = false;
        GameObject.Destroy(mainPlayer.gameObject);
        mainPlayer = null;
    }
}
