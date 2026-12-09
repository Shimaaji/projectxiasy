using cfg;
using System;
using Unity.Multiplayer.Center.Common.Analytics;
using UnityEngine;

public class GameObjectManager : Singleton<GameObjectManager>
{
    
    public void CreatePlayer(int unitId, Action<GameObject> callback = null, bool is_async = true)
    {
        Unit unit = ConfigManager.Instance.Tables.TbUnit.Get(unitId);
        string path = ResUtil.PlayerModelPath + unit.Model;
        if (is_async)
        {
            ResourceManager.Instance.LoadResourceAsync(path, callback);
        }
        else
        {
            GameObject go = ResourceManager.Instance.LoadResource(path);
            callback?.Invoke(go);
        }
    }
}
