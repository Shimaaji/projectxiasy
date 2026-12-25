using cfg;
using System;
using UnityEngine;
using UnityEngine.Events;

public class GameObjectManager : Singleton<GameObjectManager>
{
    private PlayerObj mainPlayer;
    public PlayerObj MainPlayer => mainPlayer;
    private bool isCreatedPlayer = false;
    public void CreatePlayer(int unitId)
    {
        //如果已经创建，则不用重复创建
        if (isCreatedPlayer)
        {
            return;
        }
        isCreatedPlayer = true;

        Unit unit = ConfigManager.Instance.Tables.TbUnit.Get(unitId);
        string path = ResUtil.PlayerModelPath + unit.Model;
        ResourceManager.Instance.LoadAsync<GameObject>(path, (obj) =>
        {
            GameObject go = GameObject.Instantiate(obj);
            go.transform.position = Vector3.zero;
            go.transform.rotation = Quaternion.identity;
            mainPlayer = go.AddComponent<PlayerObj>();
        });
    }

    public void RemovePlayer(int unitId)
    {
        if (!isCreatedPlayer || mainPlayer == null)
        {
            return;
        }
        isCreatedPlayer = false;
        GameObject.Destroy(mainPlayer.gameObject);
        ResourceManager.Instance.UnLoadUnusedAssets();
        mainPlayer = null;
    }
}
